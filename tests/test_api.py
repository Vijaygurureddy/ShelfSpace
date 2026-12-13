
import pytest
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