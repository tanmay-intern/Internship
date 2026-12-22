import json

import pandas as pd
import pydeck as pdk
import streamlit as st

from pipeline.job_manager import OUTPUT_DIR
from pipeline.runner import run_search
from pipeline.validation import COUNTRIES, SUPPORTED_INDUSTRIES


st.set_page_config(page_title="Business Finder", page_icon="🧑‍💼", layout="wide")

st.html(
    """<style>
.block-container {padding-top: 4rem;}
[data-testid="stMetricValue"] {font-size: 1.4rem;}
.banner {background: linear-gradient(90deg, #3f4fff, #7a5302); color: #fbfft3;
         padding: 14px 22px; border-radius: 12px;}
.banner b {font-size: 1.6rem;} .banner span {margin-left: 14px; opacity: .85;}
</style>
<div class="banner"><b>🧑‍💼 Business Finder</b><span>Search any city and see it on the map</span></div>"""
)


def show_map(df, selected):
    """Show all results; zoom in on the selected one."""
    points = df.dropna(subset=["latitude", "longitude"]).copy()
    if points.empty:
        st.info("These results have no map location.")
        return

    chosen = points.loc[[selected]] if selected in points.index else None
    if chosen is not None:
        latitude, longitude, zoom = chosen.iloc[0]["latitude"], chosen.iloc[0]["longitude"], 15
    else:
        latitude, longitude = points["latitude"].mean(), points["longitude"].mean()
        spread = max(points["latitude"].max() - points["latitude"].min(),
                     points["longitude"].max() - points["longitude"].min())
        zoom = 13 if spread < 0.03 else 11 if spread < 0.2 else 9 if spread < 1 else 7

    def layer(data, color, size):
        return pdk.Layer(
            "ScatterplotLayer", data=data[["business_name", "address", "latitude", "longitude"]],
            get_position="[longitude, latitude]", get_fill_color=color,
            get_radius=size, radius_units=pdk.types.String("pixels"), pickable=True)

    layers = [layer(points, [85, 107, 47, 200], 7)]
    if chosen is not None:
        layers.append(layer(chosen, [160, 62, 40, 255], 12))

    st.pydeck_chart(
        pdk.Deck(layers=layers,
                 initial_view_state=pdk.ViewState(latitude=latitude, longitude=longitude, zoom=zoom),
                 tooltip={"text": "{business_name}\n{address}"}),
        height=420
    )
    st.caption("Map data © OpenStreetMap contributors")


def open_job(job):
    """Load a saved job into the Search tab without calling the source again."""
    st.session_state["response"] = {"success": True, "error": None, "job": job, "results": job["results"]}


search_tab, history_tab, help_tab = st.tabs(["🔍 Search", "🗂️ Job History", "❓ Help"])

with search_tab:
    choice, banner = st.columns([1, 4], vertical_alignment="center")
    data_source = choice.radio("Data Source", ["Fixture", "Live"], index=1, horizontal=True)
    if data_source == "Fixture":
        banner.warning("**FIXTURE MODE:** sample data (Pune, Technology), not real businesses.")
    else:
        banner.success("**LIVE MODE:** real data © OpenStreetMap contributors. Needs internet.")

    with st.form("business_search_form"):
        col1, col2, col3 = st.columns(3)
        country = col1.selectbox("Country", COUNTRIES)
        city = col2.text_input("City", placeholder="Example: Pune, Nagpur, London")
        industry = col3.selectbox("Industry", SUPPORTED_INDUSTRIES, index=None,
                                  placeholder="Select an industry")
        keyword = col1.text_input("Keyword in name (optional)", placeholder="Example: cafe")
        limit = col2.number_input("Maximum Records (1-100)", value=20, step=1)
        fixture = "sample"
        if data_source == "Fixture":
            fixture = col3.selectbox(
                "Fixture Dataset", ["sample", "empty", "timeout"],
                format_func={"sample": "Sample (3 records)", "empty": "Empty (0 records)",
                             "timeout": "Simulated timeout"}.get)
        submitted = st.form_submit_button("Search", type="primary", width="stretch")

    if submitted:
        source = data_source
        if source == "Fixture" and fixture == "timeout":
            source = "Timeout Test"

        with st.spinner("Searching... live search can take up to a minute."):
            st.session_state["response"] = run_search({
                "country": country, "city": city.strip(), "industry": industry,
                "keyword": keyword.strip(), "source": source,
                "limit": None if limit is None else int(limit), "fixture": fixture
            })

    # Kept in session state so clicking a row does not lose the results.
    response = st.session_state.get("response")

    if response:
        job = response["job"]
        if not response["success"]:
            st.error(response["error"])
        if job:
            c1, c2, fetched, c3, c4 = st.columns([3, 2, 1, 1, 1])
            c1.metric("Job ID", job["job_id"], border=True)
            c2.metric("Status", job["status"], border=True)
            fetched.metric("Fetched", job["total_found"], border=True)
            c3.metric("Accepted", job["accepted"], border=True)
            c4.metric("Rejected", job["rejected"], border=True)

            # Label by the job's own source, which may differ from the radio button.
            if job["search_parameters"]["source"] != "Live":
                st.warning("These results come from **FIXTURE** test data.")
            if job.get("warning"):
                st.warning(job["warning"])

        if response["results"]:
            df = pd.DataFrame(response["results"])
            f1, f2, f3 = st.columns([1, 1, 3], vertical_alignment="center")
            need_phone = f1.checkbox("Has phone")
            need_website = f2.checkbox("Has website")
            for wanted, column in ((need_phone, "phone"), (need_website, "website")):
                if wanted:
                    df = df[df.get(column, pd.Series("", index=df.index)).fillna("") != ""]
            df = df.reset_index(drop=True)
            f3.caption(f"Showing {len(df)} of {len(response['results'])} results, most complete first.")
            left, right = st.columns([3, 2])

            with left:
                st.markdown("**Click the box at the start of a row to see it on the map**")
                event = st.dataframe(
                    df, key=f"table_{job['job_id']}_{need_phone}_{need_website}", hide_index=True, width="stretch",
                    on_select="rerun", selection_mode="single-row",
                    column_order=["business_name", "address", "phone", "website", "score"],
                    column_config={
                        "business_name": "Business", "address": "Address", "phone": "Phone",
                        "website": st.column_config.LinkColumn("Website"), "score": "Score"})
                st.download_button("📥 Download CSV", df.to_csv(index=False).encode("utf-8"),
                                   file_name=f"{job['job_id']}_results.csv", mime="text/csv")

            rows = [i for i in event.selection.rows if i < len(df)]
            selected = rows[0] if rows else None

            with right:
                if selected is None:
                    st.markdown("**All results**")
                else:
                    row = df.iloc[selected]
                    st.markdown(f"**📍 {row['business_name']}**")
                    if pd.notna(row.get("latitude")):
                        st.markdown(
                            f"[Open in OpenStreetMap](https://www.openstreetmap.org/?mlat={row['latitude']}"
                            f"&mlon={row['longitude']}#map=18/{row['latitude']}/{row['longitude']})")
                show_map(df, selected)

        elif response["success"]:
            st.warning("No matching business records were found.")

with history_tab:
    jobs = []
    for path in OUTPUT_DIR.glob("JOB-*.json"):
        try:
            jobs.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            st.warning(f"Could not read {path.name}")
    if jobs:
        history = [{"Job ID": j["job_id"], "Created (UTC)": j["created_at"][:19].replace("T", " "),
                    "City": j["search_parameters"].get("city"),
                    "Industry": j["search_parameters"].get("industry"),
                    "Source": j["search_parameters"].get("source"), "Status": j["status"],
                    "Fetched": j["total_found"], "Accepted": j["accepted"],
                    "Rejected": j["rejected"], "Error": j["error"] or j.get("warning")} for j in jobs]
        history.sort(key=lambda j: j["Created (UTC)"], reverse=True)
        st.dataframe(history, hide_index=True, width="stretch")

        saved = {j["job_id"]: j for j in jobs if j.get("results")}
        if saved:
            newest = sorted(saved, key=lambda i: saved[i]["created_at"], reverse=True)
            chosen_id = st.selectbox(
                "Open a saved search", newest,
                format_func=lambda i: f"{i} · {saved[i]['search_parameters'].get('city')} · "
                                      f"{saved[i]['search_parameters'].get('industry')}")
            st.button("Show in Search tab", on_click=open_job, args=(saved[chosen_id],))
    else:
        st.info("No searches yet.")

with help_tab:
    st.markdown(
        """1. Choose **Live** for real businesses, or **Fixture** for test data.
2. Pick a country, type a city, choose an industry and press **Search**.
3. Tick the box beside a result to zoom the map to it.
4. In **Job History**, open a saved search, then go to the **Search** tab.

OpenStreetMap does not list every business, and many entries have no phone or website.""")
