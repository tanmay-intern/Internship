
# Day 06 – Business Industry Classification and Lead Scoring System

## Project Overview

The Business Industry Classification and Lead Scoring System is a Python-based application that identifies business industries and evaluates potential business leads using a rule-based scoring approach.

The project includes:
- Python scoring backend.
- Industry classification using configurable keywords.
- Rule-based business lead scoring.
- Pandas-based data aggregation.
- Flask web application.
- HTML, CSS and JavaScript frontend.
- Individual business scoring and result display.
- CSV export of batch scoring results.

Users can enter business information through an attractive web interface and receive an explainable score out of 100.

---

## Features

### 1. Industry Classification

The system identifies a business industry using keywords configured in:

`config/categories.json`

Supported industries include:

- Rental
- Manufacturing
- Logistics
- IT
- Education
- Retail

Examples:

| Business Description | Classified Industry |
|---|---|
| Vehicle rental company | Rental |
| Automobile factory | Manufacturing |
| Cargo transportation | Logistics |
| Software development company | IT |
| Training institute | Education |
| Electronics retail shop | Retail |

If no matching industry is found, the system returns `Unknown`.

### 2. Product and Service Classification

The system supports three business offerings:

- Product
- Service
- Both

For example:

| Business | Offering |
|---|---|
| Grocery shop | Product |
| Consulting company | Service |
| Electronics shop offering repairs | Both |

All three selections are treated as valid when calculating the product/service scoring component.

### 3. Business Lead Scoring

The application calculates a score using four criteria.

| Scoring Component | Maximum Points |
|---|---:|
| Industry Match | 40 |
| Product/Service Match | 30 |
| Geographic Match | 20 |
| Contact Availability | 10 |
| **Total** | **100** |

Each criterion is evaluated independently according to the configured scoring rules.

### 4. Optional Business Information

The frontend accepts incomplete business information.

Users can leave fields blank if the information is unavailable.

| Field | Behaviour when blank |
|---|---|
| Business Name | Displays Unnamed Business |
| Industry | Industry receives 0 points |
| Product/Service | Receives 0 points |
| Location | Displays Not provided |
| Geographic Match | Defaults to No |
| Contact | Receives 0 points |

Missing information does not prevent the scoring process.

### 5. Geographic Matching

Geographic matching is manually selected by the user.

- Yes: Awards 20 points.
- No or not provided: Awards 0 points.

The location field is collected for display purposes. It does not automatically determine geographic matching.

### 6. Lead Assessment

The system determines whether a business passes the minimum acceptance threshold.

- PASS: Score of 50 or above.
- FAIL: Score below 50.

### 7. Lead Priority Classification

| Score Range | Lead Priority |
|---|---|
| 85–100 | High-Priority Lead |
| 70–84 | Priority Lead |
| 50–69 | Potential Lead |
| 25–49 | Low-Priority Prospect |
| 0–24 | Unmatched Business |

### 8. Web Application

The Flask frontend provides:

- Business information input form.
- Product, Service and Both selections.
- Optional fields.
- Geographic match selection.
- Score calculation.
- PASS/FAIL assessment.
- Lead priority display.
- Component-wise scoring explanations.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Pandas | Data processing and aggregation |
| Flask | Web application and API |
| HTML | Frontend structure |
| CSS | Website styling |
| JavaScript | Frontend interaction and API requests |
| JSON | Industry configuration and fixture data |
| CSV | Exporting scoring results |
| Unittest | Automated testing |

---

## Project Structure

```text
Day06_Industry_Scoring/
│
├── app.py
├── scoring.py
├── run_scoring.py
├── requirements.txt
├── README.md
│
├── config/
│   └── categories.json
│
├── fixtures/
│   └── businesses.json
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
│
├── tests/
│   └── test_scoring.py
│
└── output/
    └── scoring_results.csv
```

---

## Installation and Setup

### Step 1: Open the Project

Open the project folder in Visual Studio Code.

Open the VS Code terminal.

### Step 2: Install Dependencies

Run:

```powershell
py -m pip install -r requirements.txt
```

### Step 3: Start the Web Application

Run:

```powershell
py app.py
```

### Step 4: Open the Website

Open your browser and visit:

```text
http://127.0.0.1:5000
```

The Business Lead Scoring website will appear.

To stop the Flask server, press:

```text
Ctrl + C
```

---

## Running the Batch Scoring Program

The project also supports scoring multiple businesses using the sample JSON fixture.

Run:

```powershell
py run_scoring.py
```

The program:

1. Reads business records from `fixtures/businesses.json`.
2. Identifies business industries.
3. Calculates individual scores.
4. Determines lead assessment and priority.
5. Groups results by industry using Pandas.
6. Exports results to `output/scoring_results.csv`.

---

## Running Automated Tests

Run:

```powershell
py -m unittest discover -s tests -v
```

The tests verify the scoring logic and related functionality.

---

## API Endpoint

The Flask application provides the following endpoint:

### POST `/api/score`

Accepts business information in JSON format.

Example request:

```json
{
    "business_name": "City Electronics",
    "industry_text": "Retail electronics shop",
    "product_service": "both",
    "location": "Panjim, Goa",
    "geography_matched": true,
    "contact": "9876543210"
}
```

The API returns:

- Business name
- Identified industry
- Product/service classification
- Total score
- Component-wise reasons and points
- PASS/FAIL assessment
- Lead priority
- Business location

---

## Learning Objectives

The project demonstrates:

1. Python functions and modular programming.
2. Rule-based text classification using keyword matching.
3. Input handling and validation.
4. Explainable scoring systems.
5. JSON configuration and data handling.
6. Pandas groupby and aggregation.
7. Flask backend and API development.
8. HTML, CSS and JavaScript frontend integration.
9. Automated testing using unittest.
10. CSV data export.

---

## Important Notes

- This application uses rule-based scoring, not a trained machine learning model.
- Industry classification depends on the configured keywords.
- Geographic matching is manually selected.
- Contact availability checks whether contact information is provided; it does not verify whether the contact is genuine.
- Missing information receives zero points for the relevant criterion.
- The scoring result is an evaluation based on configured rules, not a guarantee of sales conversion.
- Scoring weights and acceptance thresholds can be modified according to project requirements.

---

## Project Outcome

The completed application provides a web-based interface and Python backend for classifying businesses and evaluating potential leads.

It supports multiple industries, including retail businesses that sell products, provide services, or offer both.

The system provides transparent scoring results and batch analysis to help users understand how each business is evaluated.
