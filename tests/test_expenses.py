from fastapi.testclient import TestClient


def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "Smart Expense Tracker API"}


def test_add_expense_success(client: TestClient):
    payload = {
        "title": "Grocery Shopping",
        "amount": 120.50,
        "category": "Food",
        "date": "2026-07-25"
    }
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Grocery Shopping"
    assert data["amount"] == 120.50
    assert data["category"] == "Food"
    assert data["date"] == "2026-07-25"
    assert "id" in data
    assert "created_at" in data


def test_add_expense_custom_id(client: TestClient):
    payload = {
        "id": "exp_custom_001",
        "title": "Monthly Electricity Bill",
        "amount": 85.00,
        "category": "Utilities",
        "date": "2026-07-01"
    }
    response = client.post("/api/v1/expenses", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == "exp_custom_001"


def test_add_expense_duplicate_id_failure(client: TestClient):
    payload = {
        "id": "duplicate_id",
        "title": "Lunch",
        "amount": 15.00,
        "category": "Food",
        "date": "2026-07-20"
    }
    res1 = client.post("/api/v1/expenses", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/v1/expenses", json=payload)
    assert res2.status_code == 400
    assert "already exists" in res2.json()["detail"]


def test_add_expense_validation_failures(client: TestClient):
    # Invalid amount <= 0
    res1 = client.post("/api/v1/expenses", json={
        "title": "Invalid Amount",
        "amount": -5.00,
        "category": "Test",
        "date": "2026-07-01"
    })
    assert res1.status_code == 422

    # Empty title
    res2 = client.post("/api/v1/expenses", json={
        "title": "   ",
        "amount": 10.00,
        "category": "Test",
        "date": "2026-07-01"
    })
    assert res2.status_code == 422


def test_get_all_and_category_filtering(client: TestClient):
    # Seed 3 expenses
    client.post("/api/v1/expenses", json={"title": "Apple", "amount": 2.50, "category": "Food", "date": "2026-07-01"})
    client.post("/api/v1/expenses", json={"title": "Bus Pass", "amount": 50.00, "category": "Travel", "date": "2026-07-02"})
    client.post("/api/v1/expenses", json={"title": "Burger", "amount": 12.00, "category": "Food", "date": "2026-07-03"})

    # Get all
    res_all = client.get("/api/v1/expenses")
    assert res_all.status_code == 200
    assert len(res_all.json()) == 3

    # Filter by category Food (case insensitive)
    res_food = client.get("/api/v1/expenses?category=food")
    assert res_food.status_code == 200
    assert len(res_food.json()) == 2
    for item in res_food.json():
        assert item["category"] == "Food"


def test_search_expenses(client: TestClient):
    client.post("/api/v1/expenses", json={"title": "Flight to NYC", "amount": 350.00, "category": "Travel", "date": "2026-07-01"})
    client.post("/api/v1/expenses", json={"title": "Coffee at Starbucks", "amount": 5.50, "category": "Food", "date": "2026-07-02"})

    res = client.get("/api/v1/expenses?q=flight")
    assert res.status_code == 200
    results = res.json()
    assert len(results) == 1
    assert results[0]["title"] == "Flight to NYC"


def test_get_single_expense_and_404(client: TestClient):
    res_add = client.post("/api/v1/expenses", json={"title": "Taxi", "amount": 25.00, "category": "Travel", "date": "2026-07-10"})
    exp_id = res_add.json()["id"]

    # Get existing
    res_get = client.get(f"/api/v1/expenses/{exp_id}")
    assert res_get.status_code == 200
    assert res_get.json()["id"] == exp_id

    # Get non-existent
    res_not_found = client.get("/api/v1/expenses/non_existent_id")
    assert res_not_found.status_code == 404


def test_calculate_summary(client: TestClient):
    client.post("/api/v1/expenses", json={"title": "Groceries", "amount": 100.00, "category": "Food", "date": "2026-06-15"})
    client.post("/api/v1/expenses", json={"title": "Dinner", "amount": 50.00, "category": "Food", "date": "2026-07-01"})
    client.post("/api/v1/expenses", json={"title": "Electricity", "amount": 75.00, "category": "Utilities", "date": "2026-07-10"})

    # Overall Summary
    res = client.get("/api/v1/expenses/summary")
    assert res.status_code == 200
    summary = res.json()
    assert summary["overall_total"] == 225.00
    assert summary["total_count"] == 3
    assert summary["by_category"]["Food"] == 150.00
    assert summary["by_category"]["Utilities"] == 75.00

    # Check category detail metrics
    food_detail = summary["by_category_details"]["Food"]
    assert food_detail["count"] == 2
    assert food_detail["percentage"] == 66.67

    # Check monthly breakdown
    assert summary["by_month"]["2026-06"] == 100.00
    assert summary["by_month"]["2026-07"] == 125.00

    # Summary filtered by single category
    res_filtered = client.get("/api/v1/expenses/summary?category=Food")
    assert res_filtered.status_code == 200
    summary_food = res_filtered.json()
    assert summary_food["overall_total"] == 150.00
    assert summary_food["total_count"] == 2


def test_delete_expense(client: TestClient):
    res_add = client.post("/api/v1/expenses", json={"title": "Movie Ticket", "amount": 15.00, "category": "Entertainment", "date": "2026-07-11"})
    exp_id = res_add.json()["id"]

    # Delete existing
    res_del = client.delete(f"/api/v1/expenses/{exp_id}")
    assert res_del.status_code == 204

    # Verify deleted
    res_get = client.get(f"/api/v1/expenses/{exp_id}")
    assert res_get.status_code == 404

    # Delete non-existent returns 404
    res_del_again = client.delete(f"/api/v1/expenses/{exp_id}")
    assert res_del_again.status_code == 404
