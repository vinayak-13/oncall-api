# OnCall Incident Management API (`oncall-api`)

A RESTful backend service built with **FastAPI**, **Pydantic**, and **SQLite** for registering microservices and managing incident lifecycles (`open` -> `acknowledged` -> `resolved`).

## Architecture & Engineering Highlights
- **Layered Separation:** Decouples HTTP routing (`app/routers/`), request/response validation (`app/schemas.py`), and database lifecycle management (`app/database.py`).
- **Relational Integrity:** Enforces `PRAGMA foreign_keys = ON` and service existence validation (`404 Not Found` on invalid `service_id`).
- **State Machine Enforcement:** Blocks duplicate service registrations and illegal incident transitions with `409 Conflict`.
- **Isolated Integration Tests:** Uses FastAPI `dependency_overrides` with `pytest` temporary SQLite databases (`tests/conftest.py`) to test all endpoints deterministically without mutating local data.

## Quickstart (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload