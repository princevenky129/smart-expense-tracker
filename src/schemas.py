import datetime
from typing import Dict, Optional
import uuid
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ExpenseBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200, description="Title or description of the expense", json_schema_extra={"example": "Groceries at Supermarket"})
    amount: float = Field(..., gt=0, description="Expense amount in currency unit (must be positive)", json_schema_extra={"example": 85.50})
    category: str = Field(..., min_length=1, max_length=100, description="Expense category (e.g., Food, Travel, Utilities)", json_schema_extra={"example": "Food"})
    date: datetime.date = Field(default_factory=datetime.date.today, description="Date when expense occurred (YYYY-MM-DD)", json_schema_extra={"example": "2026-07-31"})

    @field_validator('title', 'category')
    @classmethod
    def strip_and_validate_non_empty(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Field must not be empty or whitespace only")
        return stripped


class ExpenseCreate(ExpenseBase):
    id: Optional[str] = Field(default=None, description="Optional custom ID (UUID generated automatically if omitted)", json_schema_extra={"example": "exp_12345"})


class ExpenseUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    amount: Optional[float] = Field(default=None, gt=0)
    category: Optional[str] = Field(default=None, min_length=1, max_length=100)
    date: Optional[datetime.date] = None

    @field_validator('title', 'category')
    @classmethod
    def strip_if_present(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            stripped = v.strip()
            if not stripped:
                raise ValueError("Field must not be empty or whitespace only")
            return stripped
        return v


class ExpenseResponse(ExpenseBase):
    id: str = Field(..., description="Unique ID of the expense", json_schema_extra={"example": "b3d4f8a1-2c7e-4682-99ab-1d2e3f4a5b6c"})
    created_at: datetime.datetime = Field(..., description="Timestamp when the expense was recorded")


class CategorySummary(BaseModel):
    category: str
    total_amount: float
    percentage: float
    count: int


class MonthlySummary(BaseModel):
    month: str  # YYYY-MM
    total_amount: float
    count: int


class ExpenseSummaryResponse(BaseModel):
    overall_total: float = Field(..., description="Grand total of all matching expenses")
    total_count: int = Field(..., description="Total count of expenses recorded")
    by_category: Dict[str, float] = Field(..., description="Expense totals breakdown by category")
    by_category_details: Dict[str, CategorySummary] = Field(..., description="Detailed breakdown per category including percentage and count")
    by_month: Dict[str, float] = Field(..., description="Expense totals aggregated by YYYY-MM")


class ErrorResponse(BaseModel):
    detail: str
