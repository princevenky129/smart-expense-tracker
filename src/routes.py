from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from src.repository import ExpenseRepository
from src.schemas import (
    ErrorResponse,
    ExpenseCreate,
    ExpenseResponse,
    ExpenseSummaryResponse
)

router = APIRouter(prefix="/api/v1/expenses", tags=["Expenses"])

# Global repository instance defaulting to standard data directory
_default_repo = ExpenseRepository()


def get_repository() -> ExpenseRepository:
    """Dependency provider for ExpenseRepository."""
    return _default_repo


@router.post(
    "",
    response_model=ExpenseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new expense",
    description="Creates a new expense record with title, amount, category, and date. Generates UUID if id is omitted.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid input data or ID collision"},
        422: {"description": "Validation Error"}
    }
)
def create_expense(
    expense_data: ExpenseCreate,
    repo: ExpenseRepository = Depends(get_repository)
) -> ExpenseResponse:
    try:
        return repo.add(expense_data)
    except ValueError as err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(err)
        )


@router.get(
    "",
    response_model=List[ExpenseResponse],
    summary="View all expenses",
    description="Retrieves list of expenses with optional category filtering and search query.",
)
def list_expenses(
    category: Optional[str] = Query(
        default=None,
        description="Filter expenses by exact category name (case-insensitive)",
        examples=["Food"]
    ),
    search: Optional[str] = Query(
        default=None,
        alias="q",
        description="Search term to filter title or category",
        examples=["groceries"]
    ),
    repo: ExpenseRepository = Depends(get_repository)
) -> List[ExpenseResponse]:
    return repo.get_all(category=category, search=search)


@router.get(
    "/summary",
    response_model=ExpenseSummaryResponse,
    summary="Calculate total expenses and breakdowns",
    description="Calculates overall total expense amount, total count, category totals, and monthly breakdowns.",
)
def get_summary(
    category: Optional[str] = Query(
        default=None,
        description="Optional category to filter summary aggregation"
    ),
    repo: ExpenseRepository = Depends(get_repository)
) -> ExpenseSummaryResponse:
    return repo.calculate_summary(category=category)


@router.get(
    "/{expense_id}",
    response_model=ExpenseResponse,
    summary="Get single expense by ID",
    description="Retrieves detailed expense record by unique ID.",
    responses={
        404: {"model": ErrorResponse, "description": "Expense not found"}
    }
)
def get_expense(
    expense_id: str,
    repo: ExpenseRepository = Depends(get_repository)
) -> ExpenseResponse:
    expense = repo.get_by_id(expense_id)
    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with ID '{expense_id}' was not found."
        )
    return expense


@router.delete(
    "/{expense_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an expense",
    description="Removes an expense record by ID.",
    responses={
        204: {"description": "Successfully deleted expense"},
        404: {"model": ErrorResponse, "description": "Expense not found"}
    }
)
def delete_expense(
    expense_id: str,
    repo: ExpenseRepository = Depends(get_repository)
):
    deleted = repo.delete(expense_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Expense with ID '{expense_id}' was not found."
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
