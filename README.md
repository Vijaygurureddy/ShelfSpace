# ShelfSpace - Library Management System

ShelfSpace is a simple library management system built using Python and FastAPI.

## Features

- Add and view books
- Manage book copies
- Checkout books
- Return borrowed books
- Track loan details
- Search books by title and author
- Rank search results based on relevance
- REST API with error handling

## Technologies Used

- Python
- FastAPI
- Uvicorn
- Pytest

## Run the Project

Install dependencies:

```bash
python -m pip install fastapi uvicorn httpx pytest
```

Start the API:

```bash
python -m uvicorn main:app --reload
```

Open API documentation:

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

Search is case-insensitive. Results are sorted by score, and a maximum of 10 results are returned.

## Run Tests

```bash
python -m pytest -v
```