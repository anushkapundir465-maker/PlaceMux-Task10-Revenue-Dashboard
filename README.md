# PlaceMux Phase 2 - Week 3 - Revenue Dashboard

## Overview
This project is a modular, production-style Streamlit dashboard for analyzing revenue, subscriptions, and transaction activity. It is designed for clean presentation, robust data handling, and simple GitHub submission.

## Features
- Executive dashboard with KPI cards and interactive charts
- Revenue analysis by daily, weekly, monthly, quarterly, and yearly periods
- Revenue trend visualization with growth percentages
- Subscription plan analysis and ARPU comparison
- Searchable transaction detail view with filters
- Automatic sample data generation when CSV files are missing or empty
- Refresh and regeneration controls with live timestamps

## Folder Structure
- data/: CSV datasets used by the dashboard
- pages_logic/: page-level dashboard modules
- utils/: reusable data management helpers
- screenshots/: dashboard screenshots placeholder

## Technologies Used
- Python
- Streamlit
- Pandas
- Plotly
- NumPy

## Installation
```bash
pip install -r requirements.txt
```

## Running the Project
```bash
streamlit run app.py
```

## Dashboard Screenshots
Screenshots can be added to the screenshots/ folder after running the app locally.

## Future Improvements
- Add user authentication
- Integrate live database connections
- Expand forecasting and anomaly detection
- Add export to Excel
