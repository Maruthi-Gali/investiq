from datetime import date, timedelta
from decimal import Decimal
from uuid import uuid4

from backend.app.models import Company, MarketSymbol, PriceHistory


def create_test_market_symbol(db_session):
    company = Company(
        name="Test Quantitative Company",
        country_code="US",
        sector="Technology",
        industry="Software",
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


def create_test_prices(db_session, market_symbol, count=30):
    start_date = date(2026, 1, 1)

    for index in range(count):
        closing_price = Decimal("100") + Decimal(index)

        price = PriceHistory(
            market_symbol_id=market_symbol.id,
            trading_date=start_date + timedelta(days=index),
            open_price=closing_price,
            high_price=closing_price + Decimal("2"),
            low_price=closing_price - Decimal("2"),
            close_price=closing_price,
            adjusted_close=None,
            volume=100000 + (index * 1000),
        )

        db_session.add(price)

    db_session.flush()


def test_get_quantitative_analysis(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    create_test_prices(db_session, market_symbol)

    response = client.get(
        f"/api/v1/quantitative-analysis/{market_symbol.id}"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["market_symbol_id"] == str(market_symbol.id)
    assert data["total_trading_days"] == 30

    assert Decimal(data["cumulative_return"]) == Decimal("29.0000000000")

    assert Decimal(data["moving_average"]) == Decimal("119.5")

    assert Decimal(data["week_52_high"]) == Decimal("129")
    assert Decimal(data["week_52_low"]) == Decimal("100")

    assert data["maximum_drawdown"] == "0E-8" or Decimal(
        data["maximum_drawdown"]
    ) == Decimal("0")


def test_get_quantitative_analysis_with_custom_windows(
    client,
    db_session,
):
    market_symbol = create_test_market_symbol(db_session)

    create_test_prices(db_session, market_symbol)

    response = client.get(
        f"/api/v1/quantitative-analysis/{market_symbol.id}",
        params={
            "moving_average_window": 10,
            "average_volume_window": 5,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["moving_average_window"] == 10
    assert data["average_volume_window"] == 5

    assert Decimal(data["moving_average"]) == Decimal("124.5")


def test_get_quantitative_analysis_nonexistent_symbol(client):
    response = client.get(
        "/api/v1/quantitative-analysis/"
        "00000000-0000-0000-0000-000000000001"
    )

    assert response.status_code == 404


def test_get_quantitative_analysis_without_prices(
    client,
    db_session,
):
    market_symbol = create_test_market_symbol(db_session)

    response = client.get(
        f"/api/v1/quantitative-analysis/{market_symbol.id}"
    )

    assert response.status_code == 404


def test_get_quantitative_analysis_invalid_date_range(
    client,
    db_session,
):
    market_symbol = create_test_market_symbol(db_session)

    response = client.get(
        f"/api/v1/quantitative-analysis/{market_symbol.id}",
        params={
            "start_date": "2026-12-10",
            "end_date": "2026-12-01",
        },
    )

    assert response.status_code == 422


def test_get_quantitative_analysis_invalid_moving_average_window(
    client,
    db_session,
):
    market_symbol = create_test_market_symbol(db_session)

    response = client.get(
        f"/api/v1/quantitative-analysis/{market_symbol.id}",
        params={
            "moving_average_window": 0,
        },
    )

    assert response.status_code == 422


def test_get_quantitative_analysis_invalid_average_volume_window(
    client,
    db_session,
):
    market_symbol = create_test_market_symbol(db_session)

    response = client.get(
        f"/api/v1/quantitative-analysis/{market_symbol.id}",
        params={
            "average_volume_window": 300,
        },
    )

    assert response.status_code == 422