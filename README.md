# Smart Expense Tracker API

A lightweight, high-performance RESTful API for managing personal expenses, built with **Python 3**, **FastAPI**, and **Pydantic v2**. Data is persisted locally in a thread-safe JSON store (`data/expenses.json`).

---

## Features

- ➕ **Add an Expense**: Create expenses with title, amount, category, date, and optional custom ID.
- 📋 **View All Expenses**: List expenses sorted chronologically with support for category filtering (`?category=Food`) and keyword searching (`?q=coffee`).
- 📊 **Calculate Expense Summaries**: Calculate overall totals, per-category breakdown, percentage distributions, and monthly summaries (`/api/v1/expenses/summary`).
- 🔍 **Single Expense View**: Retrieve expense details by unique ID (`GET /api/v1/expenses/{id}`).
- ❌ **Delete an Expense**: Remove expenses by ID (`DELETE /api/v1/expenses/{id}`).
- 📖 **Interactive OpenAPI / Swagger Documentation**: Interactive UI automatically served at `/docs` and ReDoc at `/redoc`.

---

## Directory Structure

```
smart-expense-tracker/
├── README.md           # Documentation & instructions
├── AI_NOTES.md          # Required AI tool usage and validation log
├── pyproject.toml      # Build metadata and dependency specifications
├── requirements.txt    # Production & test dependencies
├── data/               # Auto-created storage directory (expenses.json)
├── src/
│   ├── __init__.py
│   ├── main.py          # FastAPI application & middleware configuration
│   ├── schemas.py       # Pydantic data validation schemas
│   ├── repository.py    # Thread-safe JSON file persistence repository
│   └── routes.py        # REST API endpoints & route handlers
└── tests/
    ├── __init__.py
    ├── conftest.py      # Pytest fixtures & isolated test client setup
    └── test_expenses.py # Comprehensive test suite
```

---

## Installation & Requirements

### Prerequisites
- Python 3.10 or higher
- `pip` (Python package manager)

### 1. Clone & Set Up Virtual Environment

```bash
# Navigate to project directory
cd smart-expense-tracker

# Create a virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Windows (CMD):
.\venv\Scripts\activate.bat
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Server

Start the local development server using Uvicorn:

```bash
uvicorn src.main:app --reload
```

The server will start at **`http://127.0.0.1:8000`**.

- **Interactive Swagger Docs**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc API Reference**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)
- **Health Check Endpoint**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## Running Tests

Run the full test suite using `pytest`:

```bash
pytest
```

To run with detailed output:

```bash
pytest -v
```

---

## API Endpoints & Examples

### 1. Add an Expense
- **Endpoint**: `POST /api/v1/expenses`
- **Headers**: `Content-Type: application/json`
- **Request Body**:
```json
{
  "title": "Grocery Shopping",
  "amount": 85.50,
  "category": "Food",
  "date": "2026-07-31"
}
```
- **Response** (`201 Created`):
```json
{
  "id": "c7a84e20-3b91-4f28-b80d-9a88f7b21e03",
  "title": "Grocery Shopping",
  "amount": 85.5,
  "category": "Food",
  "date": "2026-07-31",
  "created_at": "2026-07-31T18:54:00.123456"
}
```

---

### 2. View All Expenses / Filter by Category / Search
- **Endpoint**: `GET /api/v1/expenses`
- **Query Parameters**:
  - `category` (optional): Filter by exact category (e.g. `?category=Food`)
  - `q` (optional): Search query matching title or category (e.g. `?q=groceries`)
- **Response** (`200 OK`):
```json
[
  {
    "id": "c7a84e20-3b91-4f28-b80d-9a88f7b21e03",
    "title": "Grocery Shopping",
    "amount": 85.5,
    "category": "Food",
    "date": "2026-07-31",
    "created_at": "2026-07-31T18:54:00.123456"
  }
]
```

---

### 3. Calculate Summary & Aggregates
- **Endpoint**: `GET /api/v1/expenses/summary`
- **Query Parameter**: `category` (optional)
- **Response** (`200 OK`):
```json
{
  "overall_total": 225.0,
  "total_count": 3,
  "by_category": {
    "Food": 150.0,
    "Utilities": 75.0
  },
  "by_category_details": {
    "Food": {
      "category": "Food",
      "total_amount": 150.0,
      "percentage": 66.67,
      "count": 2
    },
    "Utilities": {
      "category": "Utilities",
      "total_amount": 75.0,
      "percentage": 33.33,
      "count": 1
    }
  },
  "by_month": {
    "2026-06": 100.0,
    "2026-07": 125.0
  }
}
```

---

### 4. Delete an Expense
- **Endpoint**: `DELETE /api/v1/expenses/{id}`
- **Response**: `204 No Content` on success, or `404 Not Found` if expense does not exist.
