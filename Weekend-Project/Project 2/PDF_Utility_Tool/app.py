"""
PDF Utility Tool - Streamlit frontend.
Run with:  streamlit run app.py
"""
import streamlit as st

import pdf_backend as pb

st.set_page_config(page_title="PDF Utility Tool", page_icon="📒", layout="wide")

# ------------------------------------------------------------ look & feel
# Green / warm palette .
st.html(
    """
<style>
  .hero {
    background: linear-gradient(135deg, #14532d 0%, #16a34a 60%, #65a30d 100%);
    color: #fff; padding: 28px 32px; border-radius: 16px; margin-bottom: 8px;
    box-shadow: 0 6px 18px rgba(20, 83, 45, .25);
  }
  .hero h1 { margin: 0 0 6px 0; font-size: 2rem; color: #fff; }
  .hero p  { margin: 0; opacity: .92; font-size: 1.02rem; }
  .pill {
    display: inline-block; background: rgba(255,255,255,.2);
    padding: 3px 12px; border-radius: 999px; margin: 12px 6px 0 0;
    font-size: .8rem;
  }
  .hint {
    background: #f0fdf4; border-left: 4px solid #16a34a; color: #14532d;
    padding: 10px 14px; border-radius: 8px; font-size: .92rem; margin: 6px 0 14px 0;
  }
</style>
<div class="hero">
  <h1>📒 PDF Utility Tool</h1>
  <p>Merge, split, extract, rotate, delete, compress and lock PDFs right in your browser.</p>
  <span class="pill">Merge</span><span class="pill">Split</span>
  <span class="pill">Extract</span><span class="pill">Rotate</span>
  <span class="pill">Delete</span><span class="pill">Compress</span>
  <span class="pill">Lock / Unlock</span><span class="pill">Info</span>
</div>
"""
)


def hint(text: str):
    st.html(f'<div class="hint">{text}</div>')


def show_error(e: Exception):
    st.error(f"⚠️ {e}")


def open_pdf(file):
    """Return (bytes, page_count) or (None, None) after showing an error."""
    data = file.getvalue()
    try:
        return data, pb.page_count(data)
    except Exception as e:
        show_error(ValueError(f"Could not read '{file.name}': {e}"))
        return None, None


def base_name(file) -> str:
    return file.name.rsplit(".", 1)[0]


def download_pdf(label, data, filename):
    st.download_button(label, data, file_name=filename, mime="application/pdf")


(
    tab_merge, tab_split, tab_extract, tab_rotate,
    tab_delete, tab_compress, tab_lock, tab_info,
) = st.tabs(
    [
        "🔗 Merge", "✂️ Split", "📑 Extract", "🔄 Rotate",
        "🗑️ Delete pages", "📉 Compress", "🔒 Lock / Unlock", "ℹ️ Info",
    ]
)

# ------------------------------------------------------------------ MERGE
with tab_merge:
    hint("Upload two or more PDFs. They are merged in the order listed below.")
    files = st.file_uploader(
        "Choose PDFs to merge", type="pdf", accept_multiple_files=True, key="m_up"
    )
    if files:
        order = st.multiselect(
            "Merge order (remove a file to exclude it, re-add to change order)",
            options=list(range(len(files))),
            default=list(range(len(files))),
            format_func=lambda i: f"{i + 1}. {files[i].name}",
            key="m_order",
        )
        out_name = st.text_input("Output file name", "merged", key="m_name")
        if st.button("Merge PDFs", type="primary", key="m_go"):
            try:
                result = pb.merge_pdfs([files[i].getvalue() for i in order])
                st.success(
                    f"Merged {len(order)} files into {pb.page_count(result)} pages."
                )
                download_pdf("⬇️ Download merged PDF", result, f"{out_name or 'merged'}.pdf")
            except Exception as e:
                show_error(e)

# ------------------------------------------------------------------ SPLIT
with tab_split:
    hint("Upload one PDF and choose how to cut it up. Results download as a ZIP.")
    f = st.file_uploader("Choose a PDF to split", type="pdf", key="s_up")
    if f:
        data, n = open_pdf(f)
        if n:
            st.caption(f"{f.name} - {n} pages")
            mode = st.radio(
                "Split mode",
                ["Every page", "By page ranges", "Every N pages"],
                horizontal=True, key="s_mode",
            )
            ranges, every = "", 1
            if mode == "By page ranges":
                ranges = st.text_input(
                    "Ranges (each comma-separated group becomes its own PDF)",
                    "1-3, 4-6", key="s_ranges",
                )
            elif mode == "Every N pages":
                every = st.number_input("N", 1, n, min(5, n), key="s_n")
            if st.button("Split PDF", type="primary", key="s_go"):
                try:
                    if mode == "Every page":
                        parts = pb.split_every_page(data)
                    elif mode == "By page ranges":
                        parts = pb.split_by_ranges(data, ranges)
                    else:
                        parts = pb.split_every_n(data, int(every))
                    st.success(f"Created {len(parts)} files.")
                    st.download_button(
                        "⬇️ Download all as ZIP", pb.zip_files(parts),
                        file_name=f"{base_name(f)}_split.zip", mime="application/zip",
                    )
                    with st.expander("Download files individually"):
                        for i, (name, content) in enumerate(parts):
                            st.download_button(
                                name, content, file_name=name,
                                mime="application/pdf", key=f"s_dl_{i}",
                            )
                except Exception as e:
                    show_error(e)

# --------------------------------------------------------------- EXTRACT
with tab_extract:
    hint("Pull specific pages into a new PDF. Example: <b>1,3,5-7</b>")
    f = st.file_uploader("Choose a PDF", type="pdf", key="x_up")
    if f:
        data, n = open_pdf(f)
        if n:
            st.caption(f"{f.name} - {n} pages")
            pages = st.text_input("Pages to extract", "1", key="x_pages")
            if st.button("Extract pages", type="primary", key="x_go"):
                try:
                    result = pb.extract_pages(data, pages)
                    st.success(f"Extracted {pb.page_count(result)} page(s).")
                    download_pdf("⬇️ Download extracted PDF", result, f"{base_name(f)}_extracted.pdf")
                except Exception as e:
                    show_error(e)

# ---------------------------------------------------------------- ROTATE
with tab_rotate:
    hint("Rotate pages clockwise. Leave the pages box empty to rotate <b>all</b> pages.")
    f = st.file_uploader("Choose a PDF", type="pdf", key="r_up")
    if f:
        data, n = open_pdf(f)
        if n:
            st.caption(f"{f.name} - {n} pages")
            pages = st.text_input("Pages (empty = all), e.g. 2,4-5", "", key="r_pages")
            angle = st.radio("Rotate clockwise by", [90, 180, 270], horizontal=True, key="r_angle")
            if st.button("Rotate", type="primary", key="r_go"):
                try:
                    result = pb.rotate_pages(data, pages, int(angle))
                    st.success("Pages rotated.")
                    download_pdf("⬇️ Download rotated PDF", result, f"{base_name(f)}_rotated.pdf")
                except Exception as e:
                    show_error(e)

# ---------------------------------------------------------------- DELETE
with tab_delete:
    hint("Remove unwanted pages. Example: <b>1,4-6</b>")
    f = st.file_uploader("Choose a PDF", type="pdf", key="d_up")
    if f:
        data, n = open_pdf(f)
        if n:
            st.caption(f"{f.name} - {n} pages")
            pages = st.text_input("Pages to delete", "1", key="d_pages")
            if st.button("Delete pages", type="primary", key="d_go"):
                try:
                    result = pb.delete_pages(data, pages)
                    st.success(f"Done. {n} -> {pb.page_count(result)} pages.")
                    download_pdf("⬇️ Download PDF", result, f"{base_name(f)}_trimmed.pdf")
                except Exception as e:
                    show_error(e)

# -------------------------------------------------------------- COMPRESS
with tab_compress:
    hint("Make a PDF smaller. Lower image quality gives a smaller file.")
    f = st.file_uploader("Choose a PDF", type="pdf", key="c_up")
    if f:
        data, n = open_pdf(f)
        if n:
            st.caption(f"{f.name} - {n} pages - {len(data) / 1024:.1f} KB")
            level = st.select_slider(
                "Compression level",
                options=["Light (no image loss)", "Medium (image quality 60)", "Strong (image quality 30)"],
                key="c_level",
            )
            q = {"Light": 0, "Medium": 60, "Strong": 30}[level.split(" ")[0]]
            if st.button("Compress", type="primary", key="c_go"):
                try:
                    with st.spinner("Compressing..."):
                        result = pb.compress_pdf(data, q)
                    saved = (1 - len(result) / len(data)) * 100
                    if saved <= 0:
                        st.info("This PDF could not be made smaller. Try a stronger level.")
                    else:
                        st.success(
                            f"{len(data) / 1024:.1f} KB -> {len(result) / 1024:.1f} KB "
                            f"({saved:.0f}% smaller)."
                        )
                    download_pdf("⬇️ Download PDF", result, f"{base_name(f)}_compressed.pdf")
                except Exception as e:
                    show_error(e)

# ------------------------------------------------------------ LOCK/UNLOCK
with tab_lock:
    hint("Add a password to a PDF, or remove the password from one you own.")
    mode = st.radio("What do you want to do?", ["Lock (add password)", "Unlock (remove password)"],
                    horizontal=True, key="l_mode")
    f = st.file_uploader("Choose a PDF", type="pdf", key="l_up")
    pw = st.text_input("Password", type="password", key="l_pw")
    if f and st.button("Apply", type="primary", key="l_go"):
        data = f.getvalue()
        try:
            if mode.startswith("Lock"):
                result = pb.lock_pdf(data, pw)
                st.success("PDF locked. Remember the password - it can't be recovered.")
                download_pdf("⬇️ Download locked PDF", result, f"{base_name(f)}_locked.pdf")
            else:
                result = pb.unlock_pdf(data, pw)
                st.success("PDF unlocked.")
                download_pdf("⬇️ Download unlocked PDF", result, f"{base_name(f)}_unlocked.pdf")
        except Exception as e:
            show_error(e)

# ------------------------------------------------------------------ INFO
with tab_info:
    hint("See details of a PDF and read its text.")
    f = st.file_uploader("Choose a PDF", type="pdf", key="i_up")
    if f:
        data, n = open_pdf(f)
        if n:
            try:
                info = pb.pdf_info(data)
                cols = st.columns(len(info))
                for col, (k, v) in zip(cols, info.items()):
                    col.metric(k, v)
                texts = pb.extract_text(data)
                if any(texts):
                    full = "\n\n".join(f"--- Page {i} ---\n{t}" for i, t in enumerate(texts, 1))
                    st.download_button("⬇️ Download text (.txt)", full,
                                       file_name=f"{base_name(f)}.txt", mime="text/plain")
                    page = st.number_input("Preview page text", 1, n, 1, key="i_page")
                    st.text_area("Text on this page", texts[page - 1] or "(no text on this page)",
                                 height=250, disabled=True)
                else:
                    st.info("No selectable text found (this may be a scanned PDF).")
            except Exception as e:
                show_error(e)

st.divider()
st.caption("Built with Python, Streamlit and pypdf. Files are processed in memory and not stored.")
