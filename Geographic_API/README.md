# Geographic API Discovery

## Project overview

This Python project searches OpenStreetMap geographic data for selected categories anywhere in India. Users enter a city, district, or locality; the app resolves its boundary and searches within that area. It supports:

- **Fixture mode:** reads the bundled sample JSON files; works without an internet connection.
- **Live mode:** geocodes any entered Indian city, district, town, or locality with Nominatim restricted to India, then queries an Overpass API instance within the returned boundary. It is not restricted to Pune and Goa.
- **Interactive map:** click any result row to show its marker, coordinates, and zoomable OpenStreetMap view. The map panel also links to Google Maps directions for the selected coordinates.
- **Food preference:** restaurant and cafe searches can be filtered to Any, Vegetarian, or Non-vegetarian using explicit OpenStreetMap dietary tags. Places without a matching tag are not guessed or included in filtered results.
- A small Flask backend that exposes the search as JSON for the website in `frontend/`.

## Important: what was fixed

The original connector depended on one Overpass endpoint (`overpass-api.de`) with a 30-second timeout. Public Overpass servers are shared community services and can become overloaded or unavailable. A request can therefore fail even when the query code is valid.

The updated connector:

1. Tries an Asia-focused Overpass mirror first, followed by a global public mirror and the original endpoint.
2. Uses a separate connection/read timeout.
3. Retries a temporary rate-limit/server error once, respecting `Retry-After` when supplied.
4. Moves to the next configured endpoint when a server times out or fails.
5. Returns a clear error if all endpoints fail. It never substitutes fixture data for a failed live request.
6. Requests only the configured number of output records and enforces the limit again in Python.

Public servers remain shared services, so no code can guarantee that live data will always be available. The failover logic makes the project more resilient; it does not turn public endpoints into a guaranteed service.

## Project structure

```text
Day03_Geographic_API/
├── app.py
├── server.py
├── demo.py
├── requirements.txt
├── README.md
├── config/
│   └── osm_mapping.json
├── connectors/
│   └── osm.py
├── fixtures/
│   ├── pune.json
│   └── goa.json
├── tests/
│   └── test_osm.py
├── frontend/
│   ├── code.html
│   └── style.css
└── evidence/
```

## Setup on Windows / PowerShell

Open PowerShell in the project folder:

```powershell
cd D:\Day03_Geographic_API
```

Create and activate a virtual environment (recommended):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
py -m pip install -r requirements.txt
```

## Run the backend and website

Start the Flask server:

```powershell
py server.py
```

Keep this terminal open. The backend runs at:

```text
http://127.0.0.1:5000
```

Open the website at `http://127.0.0.1:5000/`. Do not double-click the HTML file when testing API requests; open it through the Flask server so the page and API share the same origin.

Health check:

```text
http://127.0.0.1:5000/api/health
```

The search endpoint accepts a JSON POST request at `/api/discover`:

```json
{
  "city": "pune",
  "category": "restaurant",
  "limit": 5,
  "mode": "live",
  "dietary_preference": "vegetarian"
}
```

Change `"mode"` to `"live"` to query OpenStreetMap. The optional `dietary_preference` field accepts `any`, `vegetarian`, or `non_vegetarian`; use a specific preference only with `restaurant` or `cafe` and Live mode. Fixture files do not contain dietary tags, so dietary filtering is disabled in Fixture Mode.

## Run the command-line version

```powershell
py app.py
```

The CLI and website support any Indian location in Live mode. Fixture Mode remains limited to the bundled Pune and Goa sample datasets.

## Run the demonstration

```powershell
py demo.py
```

The demo shows fixture records and attempts a small live request. A live failure is reported clearly; no fake live records are inserted.

## Run automated tests

```powershell
py -m unittest tests.test_osm -v
```

The tests use mocked HTTP responses, so they do not depend on public map services being online. They cover:

- India-restricted geocoding and dynamic location boundaries
- Searching a location beyond Pune and Goa
- Filtering restaurant results by explicit vegetarian and non-vegetarian tags
- Correct category query and bounding box
- Record-limit enforcement
- Invalid category and limit validation
- Failover when the first endpoint times out

A passing test suite verifies the connector's behavior under simulated conditions. It does not guarantee that a public live server is currently reachable from your network.

## Configuration

`config/osm_mapping.json` defines category-to-OpenStreetMap-tag mappings. Location boundaries are resolved dynamically for Indian locations using Nominatim. Fixture mode remains limited to the bundled Pune and Goa sample datasets; use Live mode for other locations.

Supported categories: restaurant, hospital, school, hotel, cafe. Dietary preference filtering is available for restaurants and cafes only.

## Live API troubleshooting

If Live mode still fails:

1. Confirm that your computer has an internet connection.
2. Keep the Flask terminal open and read the error returned by the backend.
3. Try again later if all public Overpass instances are busy.
4. Use Fixture mode when you need a reliable demonstration without depending on live services.

Do not repeatedly click Search when the server returns a rate-limit response.

## OpenStreetMap attribution

Live data is from © OpenStreetMap contributors and is available under the Open Database Licence (ODbL): https://www.openstreetmap.org/copyright

The bundled fixture records are synthetic demonstration data, not live OpenStreetMap results.
