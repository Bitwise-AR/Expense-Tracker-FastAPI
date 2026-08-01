from pathlib import Path
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.routes import get_storage
from src.storage import JsonExpenseStorage


@pytest.fixture()
def client() -> TestClient:
    test_file = Path.cwd() / ".test-data" / str(uuid4()) / "expenses.json"

    def override_storage() -> JsonExpenseStorage:
        return JsonExpenseStorage(test_file)

    app.dependency_overrides[get_storage] = override_storage
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def create_expense(client: TestClient, **overrides: object) -> dict[str, object]:
    payload = {
        "title": "Lunch",
        "amount": 250.50,
        "category": "Food",
        "date": "2026-07-29",
    }
    payload.update(overrides)
    response = client.post("/expenses", json=payload)
    assert response.status_code == 201
    return response.json()["data"]


def test_create_expense(client: TestClient) -> None:
    data = create_expense(client)

    assert data["title"] == "Lunch"
    assert data["amount"] == 250.50
    assert data["category"] == "Food"
    assert data["date"] == "2026-07-29"
    assert data["id"]


@pytest.mark.parametrize(
    "payload",
    [
        {"title": "", "amount": 10, "category": "Food", "date": "2026-07-29"},
        {"title": "Lunch", "amount": 0, "category": "Food", "date": "2026-07-29"},
        {"title": "Lunch", "amount": 10, "category": "   ", "date": "2026-07-29"},
        {"title": "Lunch", "amount": 10, "category": "Food", "date": "not-a-date"},
        {"title": "Lunch", "amount": 10, "date": "2026-07-29"},
    ],
)
def test_invalid_request(client: TestClient, payload: dict[str, object]) -> None:
    response = client.post("/expenses", json=payload)

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert response.json()["message"]


def test_get_all_expenses(client: TestClient) -> None:
    create_expense(client, title="Lunch")
    create_expense(client, title="Taxi", amount=75, category="Travel")

    response = client.get("/expenses")

    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert [expense["title"] for expense in body["data"]] == ["Lunch", "Taxi"]


def test_category_filter_is_case_insensitive(client: TestClient) -> None:
    create_expense(client, title="Lunch", category="Food")
    create_expense(client, title="Coffee", amount=100, category="food")
    create_expense(client, title="Taxi", amount=75, category="Travel")

    response = client.get("/expenses", params={"category": "FOOD"})

    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data) == 2
    assert {expense["title"] for expense in data} == {"Lunch", "Coffee"}


def test_total_endpoint(client: TestClient) -> None:
    create_expense(client, amount=250.50)
    create_expense(client, amount=199.50, category="Travel")

    response = client.get("/expenses/total")

    assert response.status_code == 200
    assert response.json() == {"success": True, "data": {"total": 450.0}}


def test_category_total_endpoint(client: TestClient) -> None:
    create_expense(client, amount=250.50, category="Food")
    create_expense(client, amount=100, category="food")
    create_expense(client, amount=199.50, category="Travel")

    response = client.get("/expenses/total", params={"category": "Food"})

    assert response.status_code == 200
    assert response.json() == {
        "success": True,
        "data": {"total": 350.5, "category": "Food"},
    }


def test_delete_expense(client: TestClient) -> None:
    expense = create_expense(client)

    delete_response = client.delete(f"/expenses/{expense['id']}")
    list_response = client.get("/expenses")

    assert delete_response.status_code == 204
    assert delete_response.content == b""
    assert list_response.json()["data"] == []


def test_delete_missing_expense(client: TestClient) -> None:
    response = client.delete(f"/expenses/{uuid4()}")

    assert response.status_code == 404
    assert response.json() == {"success": False, "message": "Expense not found"}


def test_invalid_uuid(client: TestClient) -> None:
    response = client.delete("/expenses/not-a-uuid")

    assert response.status_code == 422
    assert response.json()["success"] is False
    assert "expense_id" in response.json()["message"]
