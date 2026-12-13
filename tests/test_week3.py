
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import Mock

import pytest

from models import Book, Copy
from store import (
    BookRepository,
    LoanRepository,
    SqliteBookRepository,
    SqliteLoanRepository,
)
from library_service import LibraryService, NoCopyAvailableError
from database import create_connection, initialize_database


def test_search_cache_avoids_repeated_queries():
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    book = Book("Python Programming", "John Smith", "123")
    book_repo.add(book)
    book_repo.add_copy(Copy("C1", book))

    original_list = book_repo.list
    book_repo.list = Mock(wraps=original_list)

    service = LibraryService(book_repo, loan_repo)

    service.search_books("python")
    service.search_books("python")

    assert book_repo.list.call_count == 1
    assert service.search_cache.hits == 1


def test_cache_clears_after_checkout():
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    book = Book("Python Programming", "John Smith", "123")
    book_repo.add(book)
    book_repo.add_copy(Copy("C1", book))

    service = LibraryService(book_repo, loan_repo)

    service.search_books("python")
    assert len(service.search_cache.cache) == 1

    service.checkout("123", "Vijay")

    assert len(service.search_cache.cache) == 0


def test_cache_clears_after_return():
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    book = Book("Python Programming", "John Smith", "123")
    book_repo.add(book)
    book_repo.add_copy(Copy("C1", book))

    service = LibraryService(book_repo, loan_repo)

    loan = service.checkout("123", "Vijay")
    service.search_books("python")

    assert len(service.search_cache.cache) == 1

    service.return_copy(loan.loan_id)

    assert len(service.search_cache.cache) == 0


def test_sqlite_checkout_and_sold_out(tmp_path):
    database_path = str(tmp_path / "library.db")

    initialize_database(database_path)

    connection = create_connection(database_path)
    book_repo = SqliteBookRepository(connection)
    loan_repo = SqliteLoanRepository(connection)

    book = Book("Python Programming", "John Smith", "123")
    book_repo.add(book)
    book_repo.add_copy(Copy("C1", book))

    service = LibraryService(book_repo, loan_repo)

    loan = service.checkout("123", "Vijay")

    assert loan.borrower_name == "Vijay"

    with pytest.raises(NoCopyAvailableError):
        service.checkout("123", "Another Borrower")

    connection.close()


def test_two_concurrent_checkouts_for_one_copy(tmp_path):
    database_path = str(tmp_path / "race.db")

    initialize_database(database_path)

    connection = create_connection(database_path)
    book_repo = SqliteBookRepository(connection)

    book = Book("Python Programming", "John Smith", "123")
    book_repo.add(book)
    book_repo.add_copy(Copy("C1", book))
    connection.close()

    def attempt_checkout(borrower):
        connection = create_connection(database_path)

        try:
            book_repo = SqliteBookRepository(connection)
            loan_repo = SqliteLoanRepository(connection)
            service = LibraryService(book_repo, loan_repo)

            service.checkout("123", borrower)
            return "success"

        except NoCopyAvailableError:
            return "failed"

        finally:
            connection.close()

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(
            attempt_checkout,
            ["Borrower A", "Borrower B"]
        ))

    assert results.count("success") == 1
    assert results.count("failed") == 1
