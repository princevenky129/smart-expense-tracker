from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import threading
from typing import Dict, List, Optional
import uuid

from src.schemas import ExpenseCreate, ExpenseResponse, ExpenseSummaryResponse, CategorySummary, ExpenseUpdate


class ExpenseRepository:
    """Thread-safe JSON file-backed persistence store for expenses."""

    def __init__(self, filepath: str = "data/expenses.json"):
        self.filepath = Path(filepath)
        self._lock = threading.Lock()
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Create directory and initial JSON file if not already existing."""
        if not self.filepath.parent.exists():
            self.filepath.parent.mkdir(parents=True, exist_ok=True)
        
        if not self.filepath.exists():
            with self._lock:
                self._save_to_file([])

    def _load_from_file(self) -> List[Dict]:
        """Read data from JSON file."""
        if not self.filepath.exists():
            return []
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return []

    def _save_to_file(self, data: List[Dict]) -> None:
        """Write data to JSON file atomically."""
        temp_filepath = self.filepath.with_suffix(".tmp")
        with open(temp_filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        temp_filepath.replace(self.filepath)

    def _to_response(self, item: Dict) -> ExpenseResponse:
        return ExpenseResponse(
            id=item["id"],
            title=item["title"],
            amount=float(item["amount"]),
            category=item["category"],
            date=date.fromisoformat(item["date"]) if isinstance(item["date"], str) else item["date"],
            created_at=datetime.fromisoformat(item["created_at"]) if isinstance(item["created_at"], str) else item["created_at"]
        )

    def add(self, expense_data: ExpenseCreate) -> ExpenseResponse:
        """Add a new expense."""
        with self._lock:
            records = self._load_from_file()

            expense_id = expense_data.id.strip() if expense_data.id else str(uuid.uuid4())
            
            # Check for ID collision if client provided custom ID
            if any(r["id"] == expense_id for r in records):
                raise ValueError(f"Expense with ID '{expense_id}' already exists.")

            now = datetime.now(timezone.utc)
            record = {
                "id": expense_id,
                "title": expense_data.title,
                "amount": round(expense_data.amount, 2),
                "category": expense_data.category.title(),
                "date": expense_data.date.isoformat(),
                "created_at": now.isoformat()
            }

            records.append(record)
            self._save_to_file(records)
            return self._to_response(record)

    def get_all(
        self,
        category: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[ExpenseResponse]:
        """Retrieve expenses with optional category filtering and search query."""
        records = self._load_from_file()
        filtered = []

        for record in records:
            # Filter by category if specified
            if category:
                if record["category"].lower() != category.strip().lower():
                    continue

            # Search query filter (matches title or category)
            if search:
                query = search.strip().lower()
                title_match = query in record["title"].lower()
                cat_match = query in record["category"].lower()
                if not (title_match or cat_match):
                    continue

            filtered.append(self._to_response(record))

        # Sort by date descending, then created_at descending
        filtered.sort(key=lambda x: (x.date, x.created_at), reverse=True)
        return filtered

    def get_by_id(self, expense_id: str) -> Optional[ExpenseResponse]:
        """Fetch a single expense by ID."""
        records = self._load_from_file()
        for record in records:
            if record["id"] == expense_id:
                return self._to_response(record)
        return None

    def delete(self, expense_id: str) -> bool:
        """Delete an expense by ID. Returns True if deleted, False if not found."""
        with self._lock:
            records = self._load_from_file()
            initial_count = len(records)
            updated_records = [r for r in records if r["id"] != expense_id]
            
            if len(updated_records) == initial_count:
                return False

            self._save_to_file(updated_records)
            return True

    def calculate_summary(self, category: Optional[str] = None) -> ExpenseSummaryResponse:
        """Calculate overall total expenses, category totals, and monthly breakdown."""
        expenses = self.get_all(category=category)
        
        overall_total = sum(e.amount for e in expenses)
        overall_total = round(overall_total, 2)
        total_count = len(expenses)

        category_totals: Dict[str, float] = {}
        category_counts: Dict[str, int] = {}
        monthly_totals: Dict[str, float] = {}

        for e in expenses:
            # Category totals
            cat = e.category
            category_totals[cat] = round(category_totals.get(cat, 0.0) + e.amount, 2)
            category_counts[cat] = category_counts.get(cat, 0) + 1

            # Monthly totals (YYYY-MM)
            month_key = e.date.strftime("%Y-%m")
            monthly_totals[month_key] = round(monthly_totals.get(month_key, 0.0) + e.amount, 2)

        # Build detailed category summary
        category_details: Dict[str, CategorySummary] = {}
        for cat, total in category_totals.items():
            pct = round((total / overall_total * 100), 2) if overall_total > 0 else 0.0
            category_details[cat] = CategorySummary(
                category=cat,
                total_amount=total,
                percentage=pct,
                count=category_counts[cat]
            )

        # Sort monthly totals chronologically
        sorted_monthly = dict(sorted(monthly_totals.items()))

        return ExpenseSummaryResponse(
            overall_total=overall_total,
            total_count=total_count,
            by_category=category_totals,
            by_category_details=category_details,
            by_month=sorted_monthly
        )
