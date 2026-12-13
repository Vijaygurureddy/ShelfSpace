
import sqlite3
from datetime import date

from models import Book, Copy, Loan


class BookRepository:
    def __init__(self):
        self.books = {}
        self.copies = {}


    def release_copy(self, copy_id):
        if copy_id in self.copies:
            self.copies[copy_id].is_available = True

    def add(self, book):
        self.books[book.isbn] = book

    def get(self, isbn):
        return self.books.get(isbn)

    def list(self):
        return list(self.books.values())

    def add_copy(self, copy):
        self.copies[copy.copy_id] = copy

    def get_copies_by_isbn(self, isbn):
        return [
            copy for copy in self.copies.values()
            if copy.book.isbn == isbn
        ]

    def reserve_copy(self, isbn):
        for copy in self.get_copies_by_isbn(isbn):
            if copy.is_available:
                copy.is_available = False
                return copy
        return None


class LoanRepository:
    def __init__(self):
        self.loans = {}

    def update(self, loan):
        self.loans[loan.loan_id] = loan

    def add(self, loan):
        self.loans[loan.loan_id] = loan

    def get(self, loan_id):
        return self.loans.get(loan_id)

    def list(self):
        return list(self.loans.values())


class SqliteBookRepository:
    def __init__(self, connection):
        self.connection = connection


    def release_copy(self, copy_id):
        self.connection.execute(
            """
            UPDATE copies
            SET is_available = 1
            WHERE copy_id = ?
            """,
            (copy_id,)
        )
        self.connection.commit()

    def add(self, book):
        self.connection.execute(
            """
            INSERT OR REPLACE INTO books (isbn, title, author)
            VALUES (?, ?, ?)
            """,
            (book.isbn, book.title, book.author)
        )
        self.connection.commit()

    def get(self, isbn):
        row = self.connection.execute(
            "SELECT isbn, title, author FROM books WHERE isbn = ?",
            (isbn,)
        ).fetchone()

        if row is None:
            return None

        return Book(title=row[1], author=row[2], isbn=row[0])

    def list(self):
        rows = self.connection.execute(
            "SELECT isbn, title, author FROM books"
        ).fetchall()

        return [
            Book(title=row[1], author=row[2], isbn=row[0])
            for row in rows
        ]

    def add_copy(self, copy):
        self.connection.execute(
            """
            INSERT OR REPLACE INTO copies
            (copy_id, isbn, is_available)
            VALUES (?, ?, ?)
            """,
            (copy.copy_id, copy.book.isbn, int(copy.is_available))
        )
        self.connection.commit()

    def get_copies_by_isbn(self, isbn):
        rows = self.connection.execute(
            """
            SELECT copy_id, is_available
            FROM copies
            WHERE isbn = ?
            """,
            (isbn,)
        ).fetchall()

        book = self.get(isbn)

        if book is None:
            return []

        return [
            Copy(
                copy_id=row[0],
                book=book,
                is_available=bool(row[1])
            )
            for row in rows
        ]

    def reserve_copy(self, isbn):
        try:
            self.connection.execute("BEGIN IMMEDIATE")

            row = self.connection.execute(
                """
                SELECT copy_id
                FROM copies
                WHERE isbn = ? AND is_available = 1
                LIMIT 1
                """,
                (isbn,)
            ).fetchone()

            if row is None:
                self.connection.rollback()
                return None

            self.connection.execute(
                """
                UPDATE copies
                SET is_available = 0
                WHERE copy_id = ?
                """,
                (row[0],)
            )

            self.connection.commit()

            book = self.get(isbn)

            return Copy(
                copy_id=row[0],
                book=book,
                is_available=False
            )

        except Exception:
            self.connection.rollback()
            raise


class SqliteLoanRepository:
    def __init__(self, connection):
        self.connection = connection
    def update(self, loan):
        self.connection.execute(
            """
            UPDATE loans
            SET returned = ?
            WHERE loan_id = ?
            """,
            (int(loan.returned), loan.loan_id)
        )
        self.connection.commit()
    def add(self, loan):
        self.connection.execute(
            """
            INSERT INTO loans
            (loan_id, copy_id, borrower_name, due_date, returned)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                loan.loan_id,
                loan.copy.copy_id,
                loan.borrower_name,
                loan.due_date.isoformat(),
                int(loan.returned)
            )
        )
        self.connection.commit()

    def get(self, loan_id):
        row = self.connection.execute(
            """
            SELECT loan_id, copy_id, borrower_name, due_date, returned
            FROM loans
            WHERE loan_id = ?
            """,
            (loan_id,)
        ).fetchone()

        if row is None:
            return None

        copy_row = self.connection.execute(
            """
            SELECT copy_id, isbn, is_available
            FROM copies
            WHERE copy_id = ?
            """,
            (row[1],)
        ).fetchone()

        if copy_row is None:
            return None

        book = self.connection.execute(
            "SELECT isbn, title, author FROM books WHERE isbn = ?",
            (copy_row[1],)
        ).fetchone()

        if book is None:
            return None

        copy = Copy(
            copy_id=copy_row[0],
            book=Book(title=book[1], author=book[2], isbn=book[0]),
            is_available=bool(copy_row[2])
        )

        return Loan(
            loan_id=row[0],
            copy=copy,
            borrower_name=row[2],
            due_date=date.fromisoformat(row[3]),
            returned=bool(row[4])
        )

    def list(self):
        rows = self.connection.execute(
            "SELECT loan_id FROM loans"
        ).fetchall()

        return [
            self.get(row[0])
            for row in rows
        ]
