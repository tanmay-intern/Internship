
# Day 02 - Business Data Database

## Project Overview

This project uses PostgreSQL to store business information and track observations collected from different sources.

The database contains two main tables:

- `business`
- `source_observation`

The relationship between these tables is one-to-many. One business can have multiple observations.

## Project Structure

```text
Day02/
├── app.py
├── handbook.md
├── schema.sql
├── seed.sql
├── queries.sql
├── README.md
├── evidence/
│   └── day02/
│       └── notes.md
└── tests/
```

## Database Design

### 1. Business Table

The `business` table stores basic business information.

| Column | Description |
|---|---|
| business_id | Primary key |
| name | Business name |
| city | Business city |
| industry | Business industry |
| website | Business website; can be NULL |

### 2. Source Observation Table

The `source_observation` table stores information about observations made from different sources.

| Column | Description |
|---|---|
| observation_id | Primary key |
| business_id | Foreign key referencing the business table |
| source_name | Name of the information source |
| observed_at | Date and time of observation |

## Sample Data

The database contains:

- 30 fictional businesses
- 10 businesses located in Pune
- 5 industries, with 6 businesses in each industry
- Exactly 1 business with a missing website
- 30 initial observations, one for each business

## SQL Queries

The `queries.sql` file contains queries to:

1. Find businesses by city
2. Find businesses by industry
3. Find businesses with missing websites
4. Count observations by source
5. Join business information with observation information

## Database Validation

The database was tested to verify:

- Total businesses: 30
- Businesses in Pune: 10
- Missing websites: 1
- Businesses per industry: 6
- Initial observations: 30

A foreign key test was performed using an invalid business ID. PostgreSQL correctly rejected the invalid observation.

A second observation was inserted for an existing business.

After this test:

- Total businesses: 30
- Total observations: 31
- Distinct businesses with observations: 30

This confirms that one business can have multiple observations.

## Python Integration

The `app.py` file connects Python to PostgreSQL using the Psycopg library.

It uses a parameterized SQL query to retrieve business information.

Parameterized queries separate SQL instructions from input values and help prevent SQL injection.

## Technologies Used

- PostgreSQL
- SQL
- Python
- Psycopg
- Git
- GitHub

## How to Run

1. Create a PostgreSQL database named `day02_db`.
2. Execute `schema.sql` to create the tables.
3. Execute `seed.sql` to insert sample data.
4. Execute the queries in `queries.sql`.
5. Run the Python application using:

```powershell
python app.py
```

Install Psycopg if required:

```powershell
python -m pip install "psycopg[binary]"
```

## Evidence

The `evidence/day02/notes.md` file contains notes about the implementation and validation results.

## Version Control

The project was tracked using Git and pushed to GitHub.
