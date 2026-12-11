from datetime import date
from decimal import Decimal

from backend.app.models import Company, MarketSymbol


def create_test_market_symbol(db_session):
    """Create a company and market symbol for testing."""

    company = Company(
        name="Test Technology Company",
        country_code="US",
        sector="Technology",
        industry="Software",
        website="https://example.com",
    )

    db_session.add(company)
    db_session.flush()

    market_symbol = MarketSymbol(
        company_id=company.id,
        market="US",
        exchange="NASDAQ",
        symbol="TEST",
        currency="USD",
    )

    db_session.add(market_symbol)
    db_session.flush()

    return market_symbol


def test_create_price_history(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    response = client.post(
        "/api/v1/price-history/",
        json={
            "market_symbol_id": str(market_symbol.id),
            "trading_date": "2026-12-10",
            "open_price": 100.00,
            "high_price": 120.00,
            "low_price": 90.00,
            "close_price": 110.00,
            "adjusted_close": 109.50,
            "volume": 150000,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["market_symbol_id"] == str(market_symbol.id)
    assert data["trading_date"] == "2026-12-10"
    assert Decimal(data["close_price"]) == Decimal("110.000000")
    assert data["volume"] == 150000


def test_get_price_histories(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    client.post(
        "/api/v1/price-history/",
        json={
            "market_symbol_id": str(market_symbol.id),
            "trading_date": "2026-12-10",
            "open_price": 100.00,
            "high_price": 120.00,
            "low_price": 90.00,
            "close_price": 110.00,
            "volume": 150000,
        },
    )

    response = client.get("/api/v1/price-history/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_price_history_by_id(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    create_response = client.post(
        "/api/v1/price-history/",
        json={
            "market_symbol_id": str(market_symbol.id),
            "trading_date": "2026-12-10",
            "open_price": 100.00,
            "high_price": 120.00,
            "low_price": 90.00,
            "close_price": 110.00,
            "volume": 150000,
        },
    )

    price_history_id = create_response.json()["id"]

    response = client.get(
        f"/api/v1/price-history/{price_history_id}"
    )

    assert response.status_code == 200
    assert response.json()["id"] == price_history_id


def test_update_price_history(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    create_response = client.post(
        "/api/v1/price-history/",
        json={
            "market_symbol_id": str(market_symbol.id),
            "trading_date": "2026-12-10",
            "open_price": 100.00,
            "high_price": 120.00,
            "low_price": 90.00,
            "close_price": 110.00,
            "volume": 150000,
        },
    )

    price_history_id = create_response.json()["id"]

    response = client.put(
        f"/api/v1/price-history/{price_history_id}",
        json={
            "open_price": 105.00,
            "high_price": 125.00,
            "low_price": 95.00,
            "close_price": 115.00,
            "volume": 160000,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert Decimal(data["close_price"]) == Decimal("115.000000")
    assert data["volume"] == 160000


def test_invalid_price_range(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    response = client.post(
        "/api/v1/price-history/",
        json={
            "market_symbol_id": str(market_symbol.id),
            "trading_date": "2026-12-10",
            "open_price": 130.00,
            "high_price": 120.00,
            "low_price": 90.00,
            "close_price": 110.00,
            "volume": 150000,
        },
    )

    assert response.status_code == 422


def test_duplicate_price_history(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    payload = {
        "market_symbol_id": str(market_symbol.id),
        "trading_date": "2026-12-10",
        "open_price": 100.00,
        "high_price": 120.00,
        "low_price": 90.00,
        "close_price": 110.00,
        "volume": 150000,
    }

    first_response = client.post(
        "/api/v1/price-history/",
        json=payload,
    )

    second_response = client.post(
        "/api/v1/price-history/",
        json=payload,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_delete_price_history(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    create_response = client.post(
        "/api/v1/price-history/",
        json={
            "market_symbol_id": str(market_symbol.id),
            "trading_date": "2026-12-10",
            "open_price": 100.00,
            "high_price": 120.00,
            "low_price": 90.00,
            "close_price": 110.00,
            "volume": 150000,
        },
    )

    price_history_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/api/v1/price-history/{price_history_id}"
    )

    assert delete_response.status_code == 204

    get_response = client.get(
        f"/api/v1/price-history/{price_history_id}"
    )

    assert get_response.status_code == 404