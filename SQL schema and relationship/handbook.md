# Day 02 — SQL Schema and Relationships Handbook

## 1. Purpose

This assignment demonstrates relational database design using PostgreSQL. It includes table creation, primary keys, foreign keys, seed data, SQL queries, and Python database integration.

## 2. Data Contract

### Business

Each business represents one company or organization.

| Field | Type | Rules |
|---|---|---|
| business_id | INTEGER | Primary key |
| name | VARCHAR(150) | Required |
| city | VARCHAR(100) | Required |
| industry | VARCHAR(100) | Required |
| website | VARCHAR(255) | Optional; may be NULL |

### Source Observation

Each observation records information collected about a business from a source.

| Field | Type | Rules |
|---|---|---|
| observation_id | INTEGER | Primary key |
| business_id | INTEGER | Foreign key referencing business |
| source_name | VARCHAR(150) | Required |
| observed_at | TIMESTAMP | Required |

A business may have multiple observations. Every observation must reference an existing business.

## 3. Seed Data Requirements

- Insert exactly 30 businesses.
- Include exactly 10 businesses located in Pune.
- Include 5 industries, with 6 businesses in each industry.
- Exactly 1 business must have a NULL website.
- Insert at least 1 source observation for every business.
- The initial dataset must contain 30 businesses and 30 observations.

## 4. Required SQL Queries

1. Count businesses by city.
2. Count businesses by industry.
3. Find businesses with a missing website.
4. Count observations by source.
5. Join businesses with their source observations.

## 5. Validation Requirements

- A foreign key must reject an observation referencing a nonexistent business.
- Adding a second observation for one business must result in 31 observations and 30 distinct businesses.
- The missing-website query must return exactly 1 record.
- The Pune business count must be 10.

## 6. Python Integration

Use parameterized SQL queries from Python. Do not build SQL statements by concatenating user input.

## 7. Evidence

Record the following in `evidence/day02/notes.md`:

- SQL files created
- Test commands and expected versus actual results
- Git commit hash
- Time spent
- Blockers and next steps