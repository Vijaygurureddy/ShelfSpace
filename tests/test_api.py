
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_checkout_success():
    response = client.post(
        "/checkout",
        json={
            "isbn": "B101",
            "borrower_name": "Vijay"
        }
    )

    assert response.status_code == 200
    assert response.json()["borrower_name"] == "Vijay"


def test_checkout_no_copies():
    client.post(
        "/checkout",
        json={
            "isbn": "B102",
            "borrower_name": "Rahul"
        }
    )

    response = client.post(
        "/checkout",
        json={
            "isbn": "B102",
            "borrower_name": "Arjun"
        }
    )

    assert response.status_code == 409


def test_unknown_loan():
    response = client.get("/loans/INVALID_ID")

    assert response.status_code == 404


def test_search_books():
    response = client.get("/books/search?q=Python")

    assert response.status_code == 200

    books = response.json()

    assert len(books) > 1
    assert books[0]["title"] == "Python"


def test_bulk_import_600_books():
    books = [
        {
            "title": f"Test Book {i}",
            "author": "Test Author",
            "isbn": f"W4-ISBN-{i % 550:04d}"
        }
        for i in range(600)
    ]

    response = client.post("/books/import", json=books)

    assert response.status_code == 200
    assert response.json()["added"] == 550
    assert response.json()["skipped_duplicates"] == 50
