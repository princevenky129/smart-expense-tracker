from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from src.routes import router as expense_router

app = FastAPI(
    title="Smart Expense Tracker API",
    description="""
    A RESTful API built for managing personal expenses.
    
    ### Key Features:
    - ➕ **Add Expense**: Create new expense entries with category, amount, date, and title.
    - 📋 **View Expenses**: List expenses with category filtering and keyword search.
    - 📊 **Calculate Summary**: Overall totals, category totals, and monthly breakdowns.
    - ❌ **Delete Expense**: Remove expense entries cleanly by ID.
    - 📖 **Interactive OpenAPI Documentation**: Built-in Swagger UI and ReDoc.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Enable CORS for cross-origin web client integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Expense router
app.include_router(expense_router)


@app.get("/", include_in_schema=False)
def root():
    """Redirect root path to interactive Swagger API documentation."""
    return RedirectResponse(url="/docs")


@app.get("/health", tags=["Health"], summary="API Health Check")
def health_check():
    """Health check endpoint to verify server operation."""
    return {"status": "ok", "service": "Smart Expense Tracker API"}
