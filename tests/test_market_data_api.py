from datetime import date
from uuid import uuid4

from backend.app.models import Company, MarketSymbol, PriceHistory


def create_test_market_symbol(db_session):
    company = Company(
        name="Market Data API Test Company",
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
        symbol="APITEST",
        currency="USD",
    )

    db_session.add(market_symbol)
    db_session.flush()

    return market_symbol


def test_successful_market_data_ingestion(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    response = client.post(
        f"/api/v1/market-data/ingest/{market_symbol.id}",
        json={
            "start_date": "2026-12-01",
            "end_date": "2026-12-12",
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["symbol"] == "APITEST"
    assert result["market"] == "US"
    assert result["data_source"] == "MOCK_US"
    assert result["records_retrieved"] == 1
    assert result["records_inserted"] == 1
    assert result["records_skipped"] == 0
    assert result["status"] == "completed"

    records = (
        db_session.query(PriceHistory)
        .filter(
            PriceHistory.market_symbol_id == market_symbol.id
        )
        .all()
    )

    assert len(records) == 1


def test_unknown_market_symbol_returns_404(client):
    response = client.post(
        f"/api/v1/market-data/ingest/{uuid4()}",
        json={
            "start_date": "2026-12-01",
            "end_date": "2026-12-12",
        },
    )

    assert response.status_code == 404


def test_invalid_date_range_returns_422(client, db_session):
    market_symbol = create_test_market_symbol(db_session)

    response = client.post(
        f"/api/v1/market-data/ingest/{market_symbol.id}",
        json={
            "start_date": "2026-12-12",
            "end_date": "2026-12-01",
        },
    )

    assert response.status_code == 422



def test_repeated_ingestion_does_not_create_duplicates(
    client,
    db_session,
):
    market_symbol = create_test_market_symbol(db_session)

    url = f"/api/v1/market-data/ingest/{market_symbol.id}"

    payload = {
        "start_date": "2026-12-01",
        "end_date": "2026-12-12",
    }

    first_response = client.post(url, json=payload)
    second_response = client.post(url, json=payload)

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json()["records_inserted"] == 1
    assert second_response.json()["records_inserted"] == 0
    assert second_response.json()["records_skipped"] == 1

    records = (
        db_session.query(PriceHistory)
        .filter(
            PriceHistory.market_symbol_id == market_symbol.id
        )
        .all()
    )

    assert len(records) == 1