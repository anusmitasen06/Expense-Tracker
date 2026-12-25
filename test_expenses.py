"""Run from the repository root with python -m pytest -q."""
from datetime import date, timedelta
from importlib.util import find_spec

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import database
import models


@pytest.fixture
def client(monkeypatch):
    # Reuse one SQLite connection across TestClient threads for THIS test only.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    # main creates tables during import. Redirect both startup and request
    # sessions before importing it, so neither can touch expenses.db.
    monkeypatch.setattr(database, "engine", engine)
    monkeypatch.setattr(database, "SessionLocal", sessionmaker(bind=engine))
    try:
        from main import app

        # main only imports once, but each test has a fresh database.
        models.Base.metadata.create_all(engine)
        with TestClient(app) as api:
            yield api
    finally:
        engine.dispose()


@pytest.fixture
def expense():
    return {
        "title": "Club posters",
        "amount": 25.50,
        "category": "Event Materials",
        "date": date.today().isoformat(),
        "description": "Printing",
    }


def test_expense_lifecycle(client, expense):
    assert client.get("/expenses/").json() == []
    result = client.post("/expenses/", json=expense)
    assert result.status_code == 200
    saved = result.json()
    assert saved["id"] > 0
    assert saved == {**expense, "id": saved["id"]}
    url = f"/expenses/{saved['id']}"
    assert client.get(url).json() == saved
    assert client.get("/expenses/").json() == [saved]

    replacement = {**expense, "amount": 30, "category": "Food"}
    del replacement["description"]
    updated = client.put(url, json=replacement)
    assert updated.status_code == 200
    assert updated.json() == {**replacement, "description": None, "id": saved["id"]}
    assert client.get(url).json() == updated.json()

    assert client.delete(url).status_code == 200
    assert client.get(url).status_code == 404
    assert client.delete(url).status_code == 404
    assert client.get("/expenses/").json() == []


def test_trim_and_boundaries(client, expense):
    expense.update(title="  " + "x" * 100 + "  ", category=" Food ",
                   amount="0.01", description="x" * 500)
    response = client.post("/expenses/", json=expense)
    assert response.status_code == 200
    assert response.json()["title"] == "x" * 100
    assert response.json()["category"] == "Food"
    assert response.json()["amount"] == 0.01


@pytest.mark.parametrize("field", ["title", "amount", "date", "category"])
def test_required_fields(client, expense, field):
    del expense[field]
    result = client.post("/expenses/", json=expense)
    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize("field,value", [
    ("title", ""), ("title", "  "), ("title", "x" * 101),
    ("amount", 0), ("amount", -1), ("amount", 1.234),
    ("amount", "abc"), ("amount", True), ("amount", "NaN"),
    ("category", "   "), ("category", "x" * 101),
    ("date", "2025-02-29"), ("date", 0),
    ("date", (date.today() + timedelta(days=1)).isoformat()),
    ("description", "x" * 501), ("id", 3),
])
def test_rejected_create_writes_nothing(client, expense, field, value):
    result = client.post("/expenses/", json={**expense, field: value})
    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ["body", field]
    assert client.get("/expenses/").json() == []


def test_rejected_edit_preserves_expense(client, expense):
    saved = client.post("/expenses/", json=expense).json()
    url = f"/expenses/{saved['id']}"
    response = client.put(url, json={**expense, "amount": -1, "title": "Changed"})
    assert response.status_code == 422
    assert client.get(url).json() == saved


@pytest.mark.parametrize("method", ["GET", "PUT", "DELETE"])
@pytest.mark.parametrize("expense_id,status", [
    ("abc", 422), ("0", 422), ("-1", 422), ("9223372036854775808", 422), ("999", 404)
])
def test_invalid_or_missing_id(client, expense, method, expense_id, status):
    kwargs = {"json": expense} if method == "PUT" else {}
    response = client.request(method, f"/expenses/{expense_id}", **kwargs)
    assert response.status_code == status
    if status == 404:
        assert response.json()["detail"] == "Expense not found"
    else:
        assert response.json()["detail"][0]["loc"] == ["path", "expense_id"]


def check_summary(client, expected):
    """Compare category amounts without assuming SQL GROUP BY returns a fixed order."""
    total = client.get("/summary")
    categories = client.get("/summary/categories")
    assert total.status_code == categories.status_code == 200
    assert total.json()["total_expenses"] == pytest.approx(sum(expected.values()), abs=1e-8)
    rows = categories.json()["category_expenses"]
    assert len(rows) == len(expected)
    amounts = {row["category"]: row["total"] for row in rows}
    assert amounts == pytest.approx(expected, abs=1e-8)


@pytest.fixture
def summary_client(client):
    if find_spec("member2_summary") is None:
        pytest.skip("Summary routes require Member 2's database-summary branch")
    return client


def test_empty_summary(summary_client):
    check_summary(summary_client, {})


def test_summary_after_edits_and_deletes(summary_client, expense):
    client = summary_client
    ids = []
    for title, amount, category in [
        ("Posters", 500, "Materials"),
        ("Snacks", 350, "Food"),
        ("Drinks", 150, "Food"),
    ]:
        result = client.post("/expenses/", json={
            **expense, "title": title, "amount": amount, "category": category,
        })
        assert result.status_code == 200
        ids.append(result.json()["id"])
    check_summary(client, {"Food": 500, "Materials": 500})

    snacks = f"/expenses/{ids[1]}"
    change = {**expense, "title": "Snacks", "category": "Materials"}
    assert client.put(snacks, json={**change, "amount": -1}).status_code == 422
    check_summary(client, {"Food": 500, "Materials": 500})

    assert client.put(snacks, json={**change, "amount": 300}).status_code == 200
    check_summary(client, {"Food": 150, "Materials": 800})
    drinks = f"/expenses/{ids[2]}"
    assert client.delete(drinks).status_code == 200
    assert client.delete(drinks).status_code == 404
    check_summary(client, {"Materials": 800})


def test_small_amounts(summary_client, expense):
    for amount in ("0.10", "0.20"):
        response = summary_client.post("/expenses/", json={**expense, "amount": amount})
        assert response.status_code == 200
    # Storage is Float, so allow only a tiny binary rounding difference.
    check_summary(summary_client, {"Event Materials": 0.30})


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Club Expense Tracker API is running!"}


def test_iso_week_date_is_not_a_calendar_date(client, expense):
    # Python can parse ISO week dates, but the API requires YYYY-MM-DD.
    result = client.post("/expenses/", json={**expense, "date": "2020-W01-1"})
    assert result.status_code == 422
    assert result.json()["detail"][0]["loc"] == ["body", "date"]


def test_schema_accepts_python_date(expense):
    # Internal Python callers can supply a date without converting it to JSON.
    from schemas import ExpenseCreate

    today = date.today()
    parsed = ExpenseCreate(**{**expense, "date": today})
    assert parsed.date == today
