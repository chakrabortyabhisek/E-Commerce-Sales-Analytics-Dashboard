# E-Commerce Analytics Dashboard

A full-stack analytics dashboard with Flask backend + modern animated UI.

## Features
- 5 dashboard sections: Executive Summary, Sales Analysis, Customer Analysis, Regional Analysis, Profitability
- Live data from Flask API (synthetic 5,000 orders)
- Animated KPI counters, Chart.js visualisations, responsive design
- Dark-data aesthetic with neon multi-colour accents

## Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
python app.py

# 3. Open in browser
http://localhost:5000
```

## File Structure
```
dashboard_project/
├── app.py              ← Flask backend + all API endpoints
├── requirements.txt
└── templates/
    └── index.html      ← Full dashboard UI
```

## API Endpoints
| Endpoint | Description |
|---|---|
| `GET /api/executive` | KPIs + monthly trend |
| `GET /api/sales` | Categories, sub-categories, shipping, weekly trend |
| `GET /api/customers` | RFM segments, top customers, discount usage |
| `GET /api/regional` | Revenue/margin by region and state |
| `GET /api/profitability` | Margins, discount impact, sub-category analysis |
