import pytest

from api.app import create_app
from etl.extract import extract
from etl.transform import transform


@pytest.fixture
def client():
    """A fake browser that sends requests straight to the Flask app."""
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture(scope="module")
def expected():
    """What the database SHOULD contain: the cleaned CSV."""
    return transform(extract("data/raw/sales.csv"))


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_dashboard_page_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Sales Dashboard" in response.data


def test_sales_matches_clean_csv(client, expected):
    data = client.get("/api/sales").get_json()
    assert len(data) == len(expected)
    assert {"order_id", "region", "total_amount"} <= data[0].keys()


def test_summary_matches_clean_csv(client, expected):
    data = client.get("/api/summary").get_json()
    assert data["total_orders"] == len(expected)
    assert data["total_units"] == expected["quantity"].sum()
    assert data["total_revenue"] == pytest.approx(expected["total_amount"].sum())


def test_revenue_by_region_is_sorted(client):
    data = client.get("/api/revenue/by-region").get_json()
    revenues = [row["revenue"] for row in data]
    assert revenues == sorted(revenues, reverse=True)
