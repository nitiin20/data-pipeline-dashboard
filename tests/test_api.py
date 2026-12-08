import pytest

from api.app import create_app


@pytest.fixture
def client():
    """A fake browser that sends requests straight to the Flask app."""
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_sales_returns_all_clean_rows(client):
    data = client.get("/api/sales").get_json()
    assert len(data) == 19
    assert {"order_id", "region", "total_amount"} <= data[0].keys()


def test_summary_totals(client):
    data = client.get("/api/summary").get_json()
    assert data["total_orders"] == 19
    assert data["total_revenue"] == pytest.approx(9362.74)


def test_revenue_by_region_is_sorted(client):
    data = client.get("/api/revenue/by-region").get_json()
    revenues = [row["revenue"] for row in data]
    assert revenues == sorted(revenues, reverse=True)
