
from datetime import date, timedelta
from uuid import uuid4

from models import Loan
from cache import LRUCache


class NoCopyAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class LibraryService:
    def __init__(self, book_repository, loan_repository):
        self.book_repository = book_repository
        self.loan_repository = loan_repository
        self.search_cache = LRUCache(capacity=50)

    def checkout(self, isbn, borrower_name):
        book = self.book_repository.get(isbn)

        if book is None:
            raise NoCopyAvailableError(
                f"No book found with ISBN: {isbn}"
            )

        selected_copy = self.book_repository.reserve_copy(isbn)

        if selected_copy is None:
            raise NoCopyAvailableError(
                f"No available copies for ISBN: {isbn}"
            )

        loan = Loan(
            loan_id=str(uuid4()),
            copy=selected_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        try:
            self.loan_repository.add(loan)
        except Exception:
            self.book_repository.release_copy(selected_copy.copy_id)
            raise

        self.search_cache.clear()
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
        self.loan_repository.update(loan)
        self.book_repository.release_copy(loan.copy.copy_id)

        self.search_cache.clear()
        return loan

    def search_books(self, query):
        query = query.strip().lower()

        if not query:
            return []

        cached_results = self.search_cache.get(query)

        if cached_results is not None:
            return cached_results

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

        results = [
            book for book, score in scored_books[:10]
        ]

        self.search_cache.put(query, results)
        return results
