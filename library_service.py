
from datetime import date, timedelta
from uuid import uuid4
from models import Loan


class NoCopyAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LibraryService:
    def __init__(self, book_repository, loan_repository):
        self.book_repository = book_repository
        self.loan_repository = loan_repository

    def checkout(self, isbn, borrower_name):
        book = self.book_repository.get(isbn)

        if book is None:
            raise NoCopyAvailableError(
                f"No book found with ISBN: {isbn}"
            )

        available_copies = [
            copy
            for copy in self.book_repository.get_copies_by_isbn(isbn)
            if copy.is_available
        ]

        if not available_copies:
            raise NoCopyAvailableError(
                f"No available copies for ISBN: {isbn}"
            )

        selected_copy = available_copies[0]
        selected_copy.is_available = False

        loan = Loan(
            loan_id=str(uuid4()),
            copy=selected_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        self.loan_repository.add(loan)
        return loan

    def return_copy(self, loan_id):
        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError(
                f"Loan not found: {loan_id}"
            )

        if loan.returned:
            raise LoanNotFoundError(
                f"Loan already returned: {loan_id}"
            )

        loan.returned = True
        loan.copy.is_available = True

        return loan

    def search_books(self, query):
        query = query.strip().lower()

        if not query:
            return []

        scored_books = []

        for book in self.book_repository.list():
            title = book.title.lower()
            author = book.author.lower()
            score = 0

            if title == query:
                score += 10
            elif query in title:
                score += 5

            if query in author:
                score += 3

            if score > 0:
                scored_books.append((book, score))

        scored_books.sort(
            key=lambda item: item[1],
            reverse=True
        )

        return [
            book for book, score in scored_books[:10]
        ]
