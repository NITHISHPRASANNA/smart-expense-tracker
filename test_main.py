import pytest
from fastapi.testclient import TestClient

from src.main import app, expenses

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_expenses():
    expenses.clear()

def test_add_expense():
    response = client.post(
        "/expenses",
        json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"},
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Coffee"

def test_view_all_expenses():
    client.post("/expenses", json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"})
    client.post("/expenses", json={"id": 2, "title": "Books", "amount": 12.0, "category": "Education", "date": "2026-08-01"})

    response = client.get("/expenses")
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_filter_expenses_by_category():
    client.post("/expenses", json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"})
    client.post("/expenses", json={"id": 2, "title": "Lunch", "amount": 8.0, "category": "Food", "date": "2026-08-01"})
    client.post("/expenses", json={"id": 3, "title": "Book", "amount": 12.0, "category": "Education", "date": "2026-08-01"})

    response = client.get("/expenses", params={"category": "Food"})
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert all(item["category"] == "Food" for item in response.json())

def test_total_expenses_overall():
    client.post("/expenses", json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"})
    client.post("/expenses", json={"id": 2, "title": "Book", "amount": 12.0, "category": "Education", "date": "2026-08-01"})

    response = client.get("/expenses/total")
    assert response.status_code == 200
    assert response.json() == {"category": None, "total": 15.5}

def test_total_expenses_by_category():
    client.post("/expenses", json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"})
    client.post("/expenses", json={"id": 2, "title": "Lunch", "amount": 8.0, "category": "Food", "date": "2026-08-01"})

    response = client.get("/expenses/total", params={"category": "Food"})
    assert response.status_code == 200
    assert response.json() == {"category": "Food", "total": 11.5}

def test_delete_expense():
    client.post("/expenses", json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"})

    response = client.delete("/expenses/1")
    assert response.status_code == 204
    assert client.get("/expenses").json() == []

def test_delete_expense_not_found():
    response = client.delete("/expenses/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Expense not found"

def test_duplicate_id_rejected():
    client.post("/expenses", json={"id": 1, "title": "Coffee", "amount": 3.5, "category": "Food", "date": "2026-08-02"})
    response = client.post("/expenses", json={"id": 1, "title": "Tea", "amount": 2.5, "category": "Food", "date": "2026-08-02"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Expense with this id already exists"
