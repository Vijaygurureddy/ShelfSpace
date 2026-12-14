# ShelfSpace – Deployment Guide

## 1. Requirements

- Python 3.12+
- pip
- Git

## 2. Clone the Repository

```bash
git clone https://github.com/Vijaygurureddy/ShelfSpace.git
cd ShelfSpace
```

## 3. Set Up the Environment

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```powershell
.venv\Scripts\Activate.ps1
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## 4. Environment Variables

| Variable | Description | Default |
|---|---|---|
| `SHELFSPACE_STORAGE` | Storage backend: `memory` or `sqlite` | `memory` |
| `SHELFSPACE_DATABASE` | SQLite database file path | `shelfspace.db` |

For SQLite storage:

**Windows:**
```powershell
$env:SHELFSPACE_STORAGE="sqlite"
$env:SHELFSPACE_DATABASE="shelfspace.db"
```

**Linux/macOS:**
```bash
export SHELFSPACE_STORAGE=sqlite
export SHELFSPACE_DATABASE=shelfspace.db
```

## 5. Database Initialization and Migrations

When SQLite storage is selected, ShelfSpace automatically initializes the database schema during application startup using `initialize_database()`.

The current project does not use a separate database migration framework or migration command.

For future schema changes:
1. Update the database initialization logic.
2. Test the changes against the existing database.
3. Back up production database files before applying schema changes.
4. Deploy the updated application.

## 6. Start the Application

**Production mode:**

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

**Local development mode:**

```bash
python -m uvicorn main:app --reload
```

## 7. Run the Test Suite

Run all unit, API, and integration tests:

```bash
python -m pytest -v
```

GitHub Actions automatically installs dependencies and runs the test suite on pushes and pull requests to the `main` branch.

## 8. Health Check

Open:

```text
http://127.0.0.1:8000/health
```

The health endpoint reports:
- Application health status
- Database connectivity status
- Active storage type
- Search cache size

## 9. API Documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## 10. Production Notes

- Configure SQLite storage when persistent storage is required.
- Set environment variables before starting the application.
- Use a production ASGI server configuration.
- Keep database files and secrets out of version control.
- Monitor application logs and health status.
- Back up persistent database files regularly.