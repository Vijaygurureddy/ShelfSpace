
import sqlite3


def create_connection(database_path="shelfspace.db"):
    connection = sqlite3.connect(
        database_path,
        timeout=10,
        check_same_thread=False
    )

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")

    return connection


def initialize_database(database_path="shelfspace.db"):
    connection = create_connection(database_path)

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS books (
            isbn TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS copies (
            copy_id TEXT PRIMARY KEY,
            isbn TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (isbn) REFERENCES books(isbn)
        );

        CREATE TABLE IF NOT EXISTS loans (
            loan_id TEXT PRIMARY KEY,
            copy_id TEXT NOT NULL,
            borrower_name TEXT NOT NULL,
            due_date TEXT NOT NULL,
            returned INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (copy_id) REFERENCES copies(copy_id)
        );
    """)

    connection.commit()
    connection.close()
