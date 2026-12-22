
# Day 04 – CSV Ingestion and Source Rights

## 1. Objective

Implemented a CSV ingestion system with mandatory field validation,
source permission checking, and an integrated Python workflow.

## 2. Files Created

- connectors/csv_import.py
- connectors/source_permissions.py
- fixtures/sample_suppliers.csv
- tests/test_csv_import.py
- source_permissions.csv
- main.py
- evidence/day04/notes.md

## 3. Learning Evidence

### A. Python CSV – DictReader

Section studied: DictReader and fieldnames.

Concept:
DictReader reads CSV records as dictionaries using column
headers as keys. Fieldnames helps validate required headers.

Code reference:
connectors/csv_import.py

Implementation:
- csv.DictReader()
- reader.fieldnames
- Header validation
- Value trimming

### B. Google Places Policies

Section studied: Data storage, caching and attribution.

Concept:
API access does not automatically provide permission to
store or export Google Places data. Attribution must also
follow applicable Google policies.

Code reference:
source_permissions.csv

Decision: DISABLED

### C. LinkedIn Developer Documentation

Section studied: API products, OAuth 2.0 and permissions.

Concept:
LinkedIn requires authentication and different API
products have different permission requirements.
Some require explicit approval.

Code reference:
source_permissions.csv

Decision: DISABLED

### D. IndiaMART Seller Integrations

Section studied: Lead Manager Pull API and Push API.

Concept:
IndiaMART provides seller lead-management integrations.
These are not general-purpose supplier discovery APIs.

Code reference:
source_permissions.csv

Decision: DISABLED

## 4. CSV Schema

Required columns:

- name
- country
- city
- industry
- source_ref

Validation:
- Checks mandatory headers.
- Trims unnecessary spaces.
- Rejects missing mandatory values.
- Reports rejected row numbers.

## 5. Source Permissions Schema

Columns:

- provider
- purpose
- terms_url
- access
- storage
- export
- attribution
- decision
- approver

Provider decisions:

- Google Places: DISABLED
- LinkedIn: DISABLED
- IndiaMART: DISABLED
- Manual CSV: ENABLED for test fixtures

## 6. Acceptance Test Results

| Test | Expected | Actual |
|---|---|---|
| CSV accepted | 4 | 4 |
| CSV rejected | 1 | 1 |
| Missing name | Row 6 rejected | Row 6 rejected |
| Missing header | File rejected | Passed |
| Whitespace trimming | Clean values | Passed |
| Disabled providers | Blocked | Passed |
| Manual CSV | Enabled | Passed |

Automated tests: 5 passed, 0 failed.

## 7. Integrated Workflow

Executed:

python main.py

Actual result:
- Permission verified: Manual CSV
- Accepted records: 4
- Rejected records: 1
- Workflow completed successfully.

## 8. Dependencies

- Python 3.12
- csv (Python standard library)
- unittest (Python standard library)
- pathlib (Python standard library)

No external Python packages required.

## 9. Schema Changes

Created a supplier CSV schema with five mandatory columns.

Created a source permissions CSV schema with nine columns.

No database schema changes were made.

## 10. Limitations

- No live Google Places API integration.
- No live LinkedIn API integration.
- No live IndiaMART API integration.
- Provider approval has not been obtained.
- Manual CSV uses fictional test records.
- No actual supplier discovery is performed.
- The current permission checker is a local execution gate,
  not a replacement for provider-side authorization.

## 11. Blockers

No technical blockers currently identified.

External provider integrations remain disabled pending
documented authorization and review of applicable terms.

## 12. Daily Hours

Actual time spent: [Enter actual hours]

## 13. Git Information

Commit hash: [To be added after Git commit]

## 14. Next Steps

- Review final implementation.
- Perform final acceptance testing.
- Update README.md.
- Commit and push the project to GitHub.
- Demonstrate the workflow and explain changed inputs.
