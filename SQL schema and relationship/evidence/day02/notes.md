# Day 02 — SQL Schema and Relationships Evidence

## Work completed

- Created `handbook.md` with the data contract and acceptance requirements.
- Created `schema.sql` with `business` and `source_observation` tables.
- Created `seed.sql` with 30 fictional test businesses and 30 initial observations.
- Created `queries.sql` with the five required SQL queries.
- Created `app.py` using Psycopg and a parameterized city query.
- Installed `psycopg[binary]`.

## Database validation

| Test | Expected | Actual | Result |
|---|---:|---:|---|
| Businesses | 30 | 30 | PASS |
| Pune businesses | 10 | 10 | PASS |
| Missing websites | 1 | 1 | PASS |
| Businesses per industry | 6 each | 6 each | PASS |
| Initial observations | 30 | 30 | PASS |
| Distinct businesses observed | 30 | 30 | PASS |
| Invalid business foreign key | Rejected | Rejected | PASS |
| Second observation for business 1 | 2 observations | 2 | PASS |
| Final observations | 31 | 31 | PASS |
| Final distinct businesses | 30 | 30 | PASS |

## SQL query results

All five queries executed successfully:
1. Business count by city
2. Business count by industry
3. Businesses with missing websites
4. Observation count by source
5. Business-observation join

## Python integration

- Used Psycopg to connect to PostgreSQL.
- Used a parameterized query with a `%s` placeholder.
- Tested lookup by city.

## Git

- Commit hash: a07a4ab
- Branch: master

## Time spent

Add the actual time spent on this assignment.

## Blockers and next steps

- Confirm whether the Python lookup returned 10 Pune businesses.
- Review integration with the shared project workflow if required by the internship.
