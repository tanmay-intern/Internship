
# Day 04 – CSV Ingestion and Source Rights

## Overview

This project implements a Python CSV ingestion system
with mandatory field validation and source permission checks.

## Features

1. CSV ingestion using DictReader.
2. Mandatory header validation.
3. Whitespace trimming.
4. Missing value rejection with row numbers.
5. Source permission management.
6. Disabled provider execution prevention.
7. Integrated CSV import workflow.
8. Automated unit testing.

## Project Structure

```text
Day04_CSV_Ingestion/
│
├── connectors/
│   ├── __init__.py
│   ├── csv_import.py
│   └── source_permissions.py
│
├── fixtures/
│   └── sample_suppliers.csv
│
├── tests/
│   ├── __init__.py
│   └── test_csv_import.py
│
├── evidence/
│   └── day04/
│       └── notes.md
│
├── source_permissions.csv
├── main.py
└── README.md
```

## Requirements

- Python 3.12 or later
- No external dependencies

## Run the Application

```powershell
python main.py
```

## Run Automated Tests

```powershell
python -m unittest discover -s tests -v
```

## Expected Test Results

- Accepted CSV records: 4
- Rejected CSV records: 1
- Missing header validation: Passed
- Whitespace validation: Passed
- Disabled provider checks: Passed

Total automated tests: 5 passed.

## Provider Permissions

Google Places: DISABLED

LinkedIn: DISABLED

IndiaMART: DISABLED

Manual CSV: ENABLED for test fixtures.

External providers remain disabled until appropriate
permissions and approvals are documented.

## Evidence

See evidence/day04/notes.md for learning evidence,
test results, limitations and implementation details.

## Limitations

This project currently uses local CSV fixtures.
No live external provider integrations are implemented.
