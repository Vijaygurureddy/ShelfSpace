
# ShelfSpace - Library Management System

ShelfSpace is a library management system built using Python, FastAPI, and SQLite. It supports book management, lending operations, ranked search, caching, and persistent storage.

## Features

- Add and view books
- Manage book copies
- Checkout books
- Return borrowed books
- Track loan details
- Search books by title and author
- Rank search results based on relevance
- LRU caching for search results
- Automatic cache invalidation after checkout and return
- SQLite database persistence
- Configurable in-memory or SQLite storage
- Safe concurrent checkout using SQLite transactions
- REST API with error handling

## Technologies Used

- Python
- FastAPI
- SQLite
- Uvicorn
- Pytest
- Collections OrderedDict

## Run the Project

Install dependencies:

```bash
python -m pip install fastapi uvicorn httpx pytest
```

Start the API with in-memory storage (default):

```bash
python -m uvicorn main:app --reload
```

### Enable SQLite Storage

On Windows PowerShell:

```powershell
$env:SHELFSPACE_STORAGE = "sqlite"
python -m uvicorn main:app --reload
```

SQLite data is stored in `shelfspace.db`.

To use a custom database path:

```powershell
$env:SHELFSPACE_DATABASE = "my_library.db"
```

To switch back to in-memory storage:

```powershell
$env:SHELFSPACE_STORAGE = "memory"
```

## API Documentation

After starting the server, open:

http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /checkout | Checkout a book |
| POST | /return/{loan_id} | Return a book |
| GET | /books | View all books |
| GET | /loans/{loan_id} | View loan details |
| GET | /books/search?q=python | Search books |

## Error Handling

- HTTP 409: No available copy of a book.
- HTTP 404: Loan not found.

## Search Ranking

- Exact title match: +10
- Title contains query: +5
- Author contains query: +3

Search is case-insensitive. Results are sorted by relevance, and a maximum of 10 results are returned.

## Caching

ShelfSpace uses an LRU cache implemented with Python's `OrderedDict`.

- Repeated searches reuse cached results.
- Cache entries are removed when the cache reaches its capacity.
- Cache is cleared after successful checkout and return operations.

## Concurrency Safety

SQLite checkout operations use `BEGIN IMMEDIATE` transactions to prevent two simultaneous requests from reserving the same available copy.

## Testing

Run all tests:

```bash
python -m pytest -v
```

The test suite covers:

- Library service operations
- API endpoints
- Search caching
- Cache invalidation
- SQLite integration
- Sold-out book handling
- Concurrent checkout safety
