# PDF Utility Tool (Streamlit + Python)

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Files
- `app.py` - frontend (Streamlit, styled with `st.html`)
- `pdf_backend.py` - all PDF logic (pypdf, Pillow)
- `.streamlit/config.toml` - green theme

## Tabs
Merge, Split, Extract, Rotate, Delete pages, Compress, Lock / Unlock, Info.
Page input format: `1,3,5-7` (1-based).
