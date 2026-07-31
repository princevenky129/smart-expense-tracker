import os
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.repository import ExpenseRepository
from src.routes import get_repository


@pytest.fixture
def temp_repo(tmp_path: Path) -> ExpenseRepository:
    """Fixture providing a clean ExpenseRepository using a temporary JSON file."""
    test_file = tmp_path / "test_expenses.json"
    repo = ExpenseRepository(filepath=str(test_file))
    return repo


@pytest.fixture
def client(temp_repo: ExpenseRepository) -> TestClient:
    """Fixture providing a FastAPI TestClient with repository overridden by temp_repo."""
    app.dependency_overrides[get_repository] = lambda: temp_repo
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
