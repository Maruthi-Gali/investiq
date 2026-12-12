from datetime import date

import pytest

from backend.app.models import Company, MarketSymbol, PriceHistory
from backend.app.services import market_data as market_data_service


def create_test_market_symbol(db_session):
    """Create a test company and US market symbol."""

    company = Company(
        name="Market Data Test Company",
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


def test_successful_historical_price_ingestion(db_session):
    market_symbol = create_test_market_symbol(db_session)

    result = market_data_service.ingest_historical_prices(
        db=db_session,
        market_symbol_id=market_symbol.id,
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 12),
    )

    assert result["status"] == "completed"
    assert result["symbol"] == "TEST"
    assert result["market"] == "US"
    assert result["data_source"] == "MOCK_US"
    assert result["records_retrieved"] == 1
    assert result["records_inserted"] == 1
    assert result["records_skipped"] == 0

    records = (
        db_session.query(PriceHistory)
        .filter(
            PriceHistory.market_symbol_id == market_symbol.id
        )
        .all()
    )

    assert len(records) == 1
    assert records[0].trading_date == date(2026, 12, 10)
    assert records[0].data_source_id is not None


def test_repeated_ingestion_skips_existing_records(db_session):
    market_symbol = create_test_market_symbol(db_session)

    first_result = market_data_service.ingest_historical_prices(
        db=db_session,
        market_symbol_id=market_symbol.id,
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 12),
    )

    second_result = market_data_service.ingest_historical_prices(
        db=db_session,
        market_symbol_id=market_symbol.id,
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 12),
    )

    assert first_result["records_inserted"] == 1
    assert second_result["records_inserted"] == 0
    assert second_result["records_skipped"] == 1

    records = (
        db_session.query(PriceHistory)
        .filter(
            PriceHistory.market_symbol_id == market_symbol.id
        )
        .all()
    )

    assert len(records) == 1


def test_unknown_market_symbol_raises_error(db_session):
    import uuid

    with pytest.raises(ValueError, match="Market symbol not found"):
        market_data_service.ingest_historical_prices(
            db=db_session,
            market_symbol_id=uuid.uuid4(),
            start_date=date(2026, 12, 1),
            end_date=date(2026, 12, 12),
        )


def test_invalid_date_range_raises_error(db_session):
    market_symbol = create_test_market_symbol(db_session)

    with pytest.raises(
        ValueError,
        match="start_date cannot be later than end_date",
    ):
        market_data_service.ingest_historical_prices(
            db=db_session,
            market_symbol_id=market_symbol.id,
            start_date=date(2026, 12, 12),
            end_date=date(2026, 12, 1),
        )


def test_data_source_is_reused(db_session):
    market_symbol = create_test_market_symbol(db_session)

    first_result = market_data_service.ingest_historical_prices(
        db=db_session,
        market_symbol_id=market_symbol.id,
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 12),
    )

    second_symbol = MarketSymbol(
        company_id=market_symbol.company_id,
        market="US",
        exchange="NASDAQ",
        symbol="TEST2",
        currency="USD",
    )

    db_session.add(second_symbol)
    db_session.flush()

    second_result = market_data_service.ingest_historical_prices(
        db=db_session,
        market_symbol_id=second_symbol.id,
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 12),
    )

    assert first_result["data_source"] == "MOCK_US"
    assert second_result["data_source"] == "MOCK_US"

    from backend.app.models import DataSource

    sources = (
        db_session.query(DataSource)
        .filter(DataSource.name == "MOCK_US")
        .all()
    )

    assert len(sources) == 1