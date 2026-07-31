import json
import urllib.request
import time

BASE_URL = "http://127.0.0.1:8000"

def make_request(method, endpoint, data=None):
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    body = json.dumps(data).encode("utf-8") if data else None
    
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            resp_body = resp.read().decode("utf-8")
            return status, json.loads(resp_body) if resp_body else None
    except urllib.error.HTTPError as e:
        resp_body = e.read().decode("utf-8")
        return e.code, json.loads(resp_body) if resp_body else None

def run_live_tests():
    time.sleep(1)
    print("=== LIVE API ENDPOINT VERIFICATION ===\n")

    # 1. Health Check
    status, body = make_request("GET", "/health")
    print(f"1. GET /health -> Status: {status}")
    print(f"   Response: {json.dumps(body, indent=2)}\n")

    # 2. Add Expense 1 (Food)
    exp1_payload = {
        "title": "Supermarket Groceries",
        "amount": 94.50,
        "category": "Food",
        "date": "2026-07-30"
    }
    status, exp1 = make_request("POST", "/api/v1/expenses", exp1_payload)
    print(f"2. POST /api/v1/expenses (Grocery) -> Status: {status}")
    print(f"   Created Expense ID: {exp1.get('id')}")
    print(f"   Response: {json.dumps(exp1, indent=2)}\n")

    # 3. Add Expense 2 (Travel)
    exp2_payload = {
        "title": "Train Ticket to NYC",
        "amount": 145.00,
        "category": "Travel",
        "date": "2026-07-31"
    }
    status, exp2 = make_request("POST", "/api/v1/expenses", exp2_payload)
    print(f"3. POST /api/v1/expenses (Train Ticket) -> Status: {status}")
    print(f"   Response: {json.dumps(exp2, indent=2)}\n")

    # 4. View All Expenses
    status, all_exp = make_request("GET", "/api/v1/expenses")
    print(f"4. GET /api/v1/expenses -> Status: {status}")
    print(f"   Total Expenses Found: {len(all_exp)}")
    print(f"   Response: {json.dumps(all_exp, indent=2)}\n")

    # 5. Filter Expenses by Category
    status, food_exp = make_request("GET", "/api/v1/expenses?category=Food")
    print(f"5. GET /api/v1/expenses?category=Food -> Status: {status}")
    print(f"   Food Expenses Found: {len(food_exp)}")
    print(f"   Response: {json.dumps(food_exp, indent=2)}\n")

    # 6. Search Expenses
    status, search_exp = make_request("GET", "/api/v1/expenses?q=Train")
    print(f"6. GET /api/v1/expenses?q=Train -> Status: {status}")
    print(f"   Response: {json.dumps(search_exp, indent=2)}\n")

    # 7. Summary Breakdown
    status, summary = make_request("GET", "/api/v1/expenses/summary")
    print(f"7. GET /api/v1/expenses/summary -> Status: {status}")
    print(f"   Summary Response: {json.dumps(summary, indent=2)}\n")

    # 8. Delete Expense 1
    exp1_id = exp1.get("id")
    status, _ = make_request("DELETE", f"/api/v1/expenses/{exp1_id}")
    print(f"8. DELETE /api/v1/expenses/{exp1_id} -> Status: {status}\n")

    # 9. Verify Summary after deletion
    status, summary_after = make_request("GET", "/api/v1/expenses/summary")
    print(f"9. GET /api/v1/expenses/summary (After Deletion) -> Status: {status}")
    print(f"   Summary Response: {json.dumps(summary_after, indent=2)}\n")

    print("=== LIVE API TESTS COMPLETED SUCCESSFULLY ===")

if __name__ == "__main__":
    run_live_tests()
