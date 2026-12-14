
# ShelfSpace - Deployment Guide

## 1. Requirements

- Python 3.12+
- pip
- Git

## 2. Clone the Repository

```bash
git clone https://github.com/Vijaygurureddy/ShelfSpace.git
cd ShelfSpace
```

## 3. Install Dependencies

```bash
python -m venv .venv
```

Activate the environment:

Windows:
```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:
```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

## 4. Environment Variables

| Variable | Description | Default |
|---|---|---|
| SHELFSPACE_STORAGE | Storage backend: memory or sqlite | memory |
| SHELFSPACE_DATABASE | SQLite database file path | shelfspace.db |

For SQLite storage:

Windows:
```powershell
$env:SHELFSPACE_STORAGE="sqlite"
$env:SHELFSPACE_DATABASE="shelfspace.db"
```

Linux/macOS:
```bash
export SHELFSPACE_STORAGE=sqlite
export SHELFSPACE_DATABASE=shelfspace.db
```

## 5. Database Initialization

When SQLite storage is selected, the application initializes the database schema automatically on startup using `initialize_database()`.

For future schema changes, update the database initialization logic before deploying.

## 6. Run the Application

```bash
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

For local development:

```bash
python -m uvicorn main:app --reload
```

## 7. Run Tests

```bash
python -m pytest -v
```

GitHub Actions automatically runs the test suite on pushes and pull requests to the main branch.

## 8. Health Check

Visit:

```text
/health
```

The endpoint reports application health, storage type, database connectivity status, and search cache size.

## 9. API Documentation

Swagger UI:

```text
/docs
```

## 10. Production Notes

- Configure SQLite storage or another production-ready persistent backend.
- Set environment variables before starting the application.
- Use a production ASGI server configuration.
- Keep database files and secrets out of version control.
- Monitor application logs and health status.
