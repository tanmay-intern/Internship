# Business Finder (Day 09)

## Run
    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements.txt
    .venv\Scripts\python -m streamlit run app.py
    .venv\Scripts\python -m unittest discover -s tests -t . -v

## Dependencies
See `requirements.txt`: streamlit, pandas, pydeck, pycountry.

## Data sources
- Fixture: sample records in `fixtures/` with made-up map points.
- Live: OpenStreetMap (Nominatim for cities, Overpass for businesses). No API key.
  Data © OpenStreetMap contributors.

## Schema changes
- Records add: phone, website, address, latitude, longitude.
- Job JSON in `output/` now stores `results`.
- Score now counts name, map location, address, phone and website (20 each).

## Supported values
- Country: any ISO country. City: any city OpenStreetMap finds (Live); Pune for the fixture.
- Category: the seven industries in the form. Sources: Fixture, Live.

## Limitations
- Public servers can be slow or refuse requests. The backup search returns at most 40.
- Only some businesses are listed, often without contact details.
- A city is searched as a rectangle, so some results may lie just outside it.
- Duplicate names in one city are removed, including separate branches.
- Jobs are local JSON files, not a shared database.
