
import pytest
from datetime import date, timedelta

from models import Book, Copy
from store import BookRepository, LoanRepository
from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
)


@pytest.fixture
def setup_library():
    book_repo = BookRepository()
    loan_repo = LoanRepository()

    book = Book(
        title="Python Programming",
        author="John Smith",
        isbn="123456789"
    )

    copy = Copy(
        copy_id="COPY001",
        book=book
    )

    book_repo.add(book)
    book_repo.add_copy(copy)

    service = LibraryService(book_repo, loan_repo)

    return service, copy


def test_successful_checkout(setup_library):
    service, copy = setup_library

    loan = service.checkout("123456789", "Vijay")

    assert loan.borrower_name == "Vijay"
    assert loan.due_date == date.today() + timedelta(days=14)
    assert copy.is_available is False


def test_checkout_no_copies_available(setup_library):
    service, copy = setup_library

    service.checkout("123456789", "Vijay")

    with pytest.raises(NoCopyAvailableError):
        service.checkout("123456789", "Rahul")


def test_successful_return(setup_library):
    service, copy = setup_library

    loan = service.checkout("123456789", "Vijay")
    service.return_copy(loan.loan_id)

    assert loan.returned is True
    assert copy.is_available is True


def test_return_already_returned_loan(setup_library):
    service, copy = setup_library

    loan = service.checkout("123456789", "Vijay")
    service.return_copy(loan.loan_id)

    with pytest.raises(LoanNotFoundError):
        service.return_copy(loan.loan_id)


def test_return_nonexistent_loan(setup_library):
    service, copy = setup_library

    with pytest.raises(LoanNotFoundError):
        service.return_copy("INVALID_ID")


def test_checkout_unknown_isbn(setup_library):
    service, copy = setup_library

    with pytest.raises(NoCopyAvailableError):
        service.checkout("INVALID_ISBN", "Vijay")
