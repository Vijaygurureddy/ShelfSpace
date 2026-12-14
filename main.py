
import os
import logging
import time

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

from models import Book, Copy
from store import (
    BookRepository,
    LoanRepository,
    SqliteBookRepository,
    SqliteLoanRepository,
)
from database import create_connection, initialize_database
from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
)

app = FastAPI(title="ShelfSpace Library API")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("shelfspace")


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)

    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "request_completed method=%s path=%s status_code=%s duration_ms=%.2f",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms
    )

    return response


sample_books = [
    ("Python Basics", "Vijay Guru Reddy", "B101"),
    ("Learn Python", "Arjun", "B102"),
    ("Java Notes", "Kiran", "B103"),
    ("Python Projects", "Sneha", "B104"),
    ("My First Java", "Ravi", "B105"),
    ("Web Basics", "Priya", "B106"),
    ("HTML Guide", "Neha", "B107"),
    ("CSS Tricks", "Vikram", "B108"),
    ("Machine Learning", "Vijay Guru Reddy", "B109"),
    ("AI Basics", "Rahul", "B110"),
    ("Data Science", "Arjun", "B111"),
    ("Python Guide", "Kiran", "B112"),
    ("Java Projects", "Sneha", "B113"),
    ("Computer Basics", "Ravi", "B114"),
    ("Database Notes", "Anil", "B115"),
    ("Learn Coding", "Priya", "B116"),
    ("Programming Fun", "Neha", "B117"),
    ("Python for All", "Vikram", "B118"),
    ("Web Projects", "Vijay Guru Reddy", "B119"),
    ("Coding Basics", "Arjun", "B120"),
    ("Python", "Test Author", "B121"),
]


storage_type = os.getenv("SHELFSPACE_STORAGE", "memory").lower()

connection = None

if storage_type == "sqlite":
    database_path = os.getenv(
        "SHELFSPACE_DATABASE",
        "shelfspace.db"
    )

    initialize_database(database_path)
    connection = create_connection(database_path)

    book_repo = SqliteBookRepository(connection)
    loan_repo = SqliteLoanRepository(connection)

    if not book_repo.list():
        for title, author, isbn in sample_books:
            book = Book(title, author, isbn)
            book_repo.add(book)
            book_repo.add_copy(Copy("C" + isbn, book))

elif storage_type == "memory":
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    for title, author, isbn in sample_books:
        book = Book(title, author, isbn)
        book_repo.add(book)
        book_repo.add_copy(Copy("C" + isbn, book))

else:
    raise ValueError(
        "SHELFSPACE_STORAGE must be 'memory' or 'sqlite'"
    )


library_service = LibraryService(book_repo, loan_repo)


class CheckoutRequest(BaseModel):
    isbn: str
    borrower_name: str


class ImportBookRequest(BaseModel):
    title: str
    author: str
    isbn: str


@app.post("/checkout")
def checkout_book(request: CheckoutRequest):
    try:
        loan = library_service.checkout(
            request.isbn,
            request.borrower_name
        )
        return {
            "loan_id": loan.loan_id,
            "book_title": loan.copy.book.title,
            "borrower_name": loan.borrower_name,
            "due_date": str(loan.due_date),
        }
    except NoCopyAvailableError as error:
        raise HTTPException(status_code=409, detail=str(error))


@app.post("/return/{loan_id}")
def return_book(loan_id: str):
    try:
        loan = library_service.return_copy(loan_id)
        return {
            "message": "Book returned successfully",
            "loan_id": loan.loan_id,
        }
    except LoanNotFoundError as error:
        raise HTTPException(status_code=404, detail=str(error))


@app.get("/books")
def get_books():
    return [
        {
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn,
        }
        for book in book_repo.list()
    ]


@app.get("/loans/{loan_id}")
def get_loan(loan_id: str):
    loan = loan_repo.get(loan_id)

    if loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")

    return {
        "loan_id": loan.loan_id,
        "book_title": loan.copy.book.title,
        "borrower_name": loan.borrower_name,
        "due_date": str(loan.due_date),
        "returned": loan.returned,
    }


@app.get("/books/search")
def search_books(q: str):
    results = library_service.search_books(q)

    return [
        {
            "title": book.title,
            "author": book.author,
            "isbn": book.isbn,
        }
        for book in results
    ]


@app.post("/books/import")
def import_books(books: list[ImportBookRequest]):
    existing_isbns = {
        book.isbn for book in book_repo.list()
    }

    seen_isbns = set(existing_isbns)

    added = 0
    skipped = 0

    for item in books:
        if item.isbn in seen_isbns:
            skipped += 1
            continue

        book = Book(
            title=item.title,
            author=item.author,
            isbn=item.isbn
        )

        book_repo.add(book)
        book_repo.add_copy(Copy("C" + item.isbn, book))

        seen_isbns.add(item.isbn)
        added += 1

    if added:
        library_service.search_cache.clear()

    return {
        "message": "Book import completed",
        "added": added,
        "skipped_duplicates": skipped
    }


@app.get("/health")
def health_check():
    database_connected = True

    if storage_type == "sqlite":
        try:
            connection.execute("SELECT 1")
        except Exception:
            database_connected = False

    return {
        "status": "healthy" if database_connected else "unhealthy",
        "database_connected": database_connected,
        "storage_type": storage_type,
        "cache_size": len(library_service.search_cache.cache)
    }
