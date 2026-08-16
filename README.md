# Data Analytics & Decision Support Platform

A full-stack restaurant analytics dashboard built with **FastAPI** (backend) and **vanilla HTML/CSS/JS** (frontend).

## Project Structure

```
dashboard_project/
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── requirements.txt           # Python dependencies
│   ├── models/
│   │   └── schemas.py             # Pydantic response models
│   └── services/
│       └── data_processor.py      # CSV → dashboard metrics logic
├── frontend/
│   ├── index.html                 # Main dashboard page
│   ├── css/
│   │   └── styles.css             # Dashboard styling
│   └── js/
│       ├── api.js                 # API calls
│       ├── charts.js              # Chart.js rendering
│       └── app.js                 # Main app logic & tab switching
├── generate_sample_data.py        # Script to generate test CSV
└── README.md
```

## Setup & Run

### 1. Generate sample data (optional)

```bash
python generate_sample_data.py
```

This creates `sample_data.csv` with ~3700 orders across 6 months.

### 2. Start the backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Open the frontend

Open `frontend/index.html` in your browser (or use a local server):

```bash
cd frontend
python -m http.server 3000
```

Then visit **http://localhost:3000**.

### 4. Upload data

1. Click **Choose File** and select `sample_data.csv` (or your own CSV/Excel).
2. Click **Generate Dashboard**.
3. The Revenue Dashboard tab will populate with KPIs and charts.
4. Other tabs display "In Progress" placeholders.

## CSV Columns

| Column | Required | Description |
|--------|----------|-------------|
| customer_name | Yes | Customer's full name |
| customer_phone | Yes | Phone number (used for repeat customer analysis) |
| date | Yes | Order date (DD-MM-YYYY) |
| time | Yes | Order time (HH:MM) |
| order_id | Yes | Unique order identifier |
| order_items | Yes | Item name |
| order_value | Yes | Item price × quantity |
| total_bill | Yes | Final bill after discounts |
| order_channel | Yes | Dine-in / Zomato / Swiggy / Direct Online |
| category | Yes | Food category (Starters, Main Course, etc.) |
| food_cost | Yes | Cost of ingredients |
| quantity | No | Item quantity (defaults to 1) |
| discount | No | Discount applied |
| payment_method | No | Cash / UPI / Credit Card / etc. |

## API Endpoints

- `POST /api/upload` — Upload CSV/Excel, returns dashboard JSON
- `GET /health` — Health check
