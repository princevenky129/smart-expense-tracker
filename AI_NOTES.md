# AI Collaboration & Engineering Notes (`AI_NOTES.md`)

This document outlines the workflow, decision-making, code generation, validation, and refactoring choices made in partnership with AI assistance during the development of the **Smart Expense Tracker API**.

---

## 1. Code Attribution: AI-Generated vs. Human-Driven

### AI-Generated Components (Scaffolding & Templates)
- **Initial Boilerplate**: Initial FastAPI router structure, Uvicorn server setup, and CORS middleware configurations in `src/main.py`.
- **Pydantic Schemas**: Initial schema field definitions in `src/schemas.py` (`ExpenseBase`, `ExpenseResponse`).
- **Basic Route Skeleton**: CRUD function signatures matching standard FastAPI conventions in `src/routes.py`.
- **Pytest Boilerplate**: Standard fixture setup structure in `tests/conftest.py`.

### Human-Driven & Custom Logic
- **Architecture & Persistence Strategy**: Designed a clean Repository pattern in `src/repository.py` separating business storage logic from HTTP routes, ensuring data operations are decoupled from FastAPI context.
- **Thread Safety & Atomic File Operations**: Implemented explicit file locking (`threading.Lock`) and atomic write patterns (writing to `.tmp` file and replacing target) to prevent corrupted JSON files during concurrent API requests.
- **Validation Rules & Normalization**: Custom field validators in Pydantic for string whitespace stripping, non-empty validation, and category capitalization normalization (`category.title()`).
- **Aggregated Analytics Calculations**: Formatted summary computation logic calculating grand totals, percentage shares, count metrics, and ISO monthly (`YYYY-MM`) breakdowns.
- **Isolated Test Architecture**: Designed test isolation using Pytest dependency overrides (`app.dependency_overrides[get_repository]`), ensuring tests operate on isolated temporary JSON files without altering development/production data.

---

## 2. Validation, Testing & Refactoring of AI Output

### A. Thread Safety & Race Conditions in JSON File Persistence
- **AI Output Initially**: The AI initially suggested a basic `json.dump()` call directly writing to `expenses.json` inside the repository methods.
- **Issue Identified**: Concurrent HTTP requests (or fast consecutive test runs) could read partially written JSON files or overwrite each other's state, leading to `json.JSONDecodeError` or data loss.
- **Changes Made**: 
  1. Added a `threading.Lock()` instance inside `ExpenseRepository`.
  2. Implemented atomic file writes by writing data first to `expenses.json.tmp` and performing an atomic OS rename (`replace()`) to target file.
- **Why**: Guarantees data durability and integrity under concurrent read/write workloads.

### B. Validation of Input Data & Error Responses
- **AI Output Initially**: The AI allowed negative numbers or zero for `amount`, empty spaces `"   "` for `title`, and unvalidated string IDs.
- **Issue Identified**: Invalid financial data (such as negative expenses or blank titles) could pollute calculations.
- **Changes Made**:
  1. Added `gt=0` constraint on `amount` in Pydantic schema.
  2. Added `@field_validator` on `title` and `category` to strip whitespace and reject blank input.
  3. Added collision check when custom client IDs are provided, raising HTTP 400 with a clean error message if duplicate IDs are posted.
- **Why**: Prevents garbage data entry and provides clear client-facing error messages (`422 Unprocessable Entity` vs `400 Bad Request`).

### C. Category & Search Query Matching
- **AI Output Initially**: Filtering relied on exact case-sensitive string match (e.g. searching "food" would miss "Food").
- **Changes Made**:
  1. Normalized stored category names to `.title()` case.
  2. Implemented case-insensitive matching (`.lower()`) for query parameter filters (`?category=food`) and text search (`?q=...`).
- **Why**: Significantly improves API usability and user experience when filtering expenses.

---

## 3. Discarded AI Suggestions & Rationale

| AI Suggestion | Decision | Rationale |
| :--- | :--- | :--- |
| **Using SQLite / SQLAlchemy ORM** | ❌ **Discarded** | The assignment explicitly stated *"No database is required. Data can be stored in memory or a local JSON file."* Adding SQLite would introduce unnecessary schema setup complexity and dependencies without adding value for a 4-hour take-home scope. |
| **Global In-Memory List without Persistence** | ❌ **Discarded** | While in-memory store satisfies minimum requirements, storing data in a local JSON file allows persistent verification across server restarts, making manual testing with Uvicorn and Swagger UI much more realistic and durable. |
| **Complex Pagination (Limit/Offset)** | ❌ **Discarded** | Suggested by AI as a standard REST practice. Discarded to keep the scope focused and clean, adhering strictly to the required assignment specifications without over-engineering. |
| **Using `os.system` / `subprocess` in tests** | ❌ **Discarded** | AI suggested launching actual uvicorn server in subprocess for testing. Replaced with FastAPI's native `TestClient` (backed by `httpx`), providing significantly faster, cleaner, in-process test execution. |

---

## 4. Summary of Verification & Test Coverage

The test suite in `tests/test_expenses.py` covers:
- ✅ Expense creation with auto-generated UUIDs and custom client IDs.
- ✅ Validation rules (rejecting negative amounts, zero amounts, blank titles).
- ✅ Rejection of duplicate expense IDs (400 Bad Request).
- ✅ Category filtering and text query search (`?category=...`, `?q=...`).
- ✅ Retrieval of single expense records and handling non-existent IDs (404 Not Found).
- ✅ Overall summary aggregation, percentage breakdown, and monthly time-series breakdown (`GET /api/v1/expenses/summary`).
- ✅ Deletion of expense records (204 No Content) and subsequent 404 verification.
- ✅ Full isolation of test state using temporary files in Pytest fixtures.
