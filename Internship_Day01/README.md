Business Data Analysis — Day 1
Project Overview

This project uses Python and Pandas to analyse a sample business dataset containing businesses from Pune, Goa, and Mumbai.

Project Structure
text
Data_D1/
├── data/
│   └── fixtures/
│       └── businesses.csv
├── src/
│   └── baseline.py
├── evidence/
│   └── day01/
│       └── notes.md
├── requirements.txt
├── .gitignore
└── README.md

Requirements
Python 3
Pandas 3.1.2
Setup

Create a virtual environment:

bash
python -m venv .venv


Activate it in Windows PowerShell:

powershell
.\.venv\Scripts\Activate.ps1


Install dependencies:

bash
python -m pip install -r requirements.txt

Run the Program
bash
python src/baseline.py

Dataset Schema
Column	Description
business_id	Unique business identifier
business_name	Business name
city	Business city
industry	Business industry
email	Sample email address
website	Sample website
Expected Baseline Results
Total businesses: 30
Pune: 10
Goa: 10
Mumbai: 10
Six businesses in each of the five industries
Limitations
The dataset contains synthetic sample records.
The program currently analyses the local fixture CSV.
Integration with the company's shared repository is pending access to that repository.