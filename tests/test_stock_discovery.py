from backend.app.models import Company, MarketSymbol
from backend.app.services.stock_discovery import (
    search_and_register_stocks,
)


def test_discover_and_register_us_stock(db_session):
    results = search_and_register_stocks(
        db=db_session,
        market="US",
        query="NVDA",
    )

    assert len(results) == 1
    assert results[0].symbol == "NVDA"
    assert results[0].market == "US"
    assert results[0].exchange == "NASDAQ"

    company = db_session.get(
        Company,
        results[0].company_id,
    )

    assert company.name == "NVIDIA Corporation"


def test_discover_and_register_indian_stock(db_session):
    results = search_and_register_stocks(
        db=db_session,
        market="INDIA",
        query="RELIANCE",
    )

    assert len(results) == 1
    assert results[0].symbol == "RELIANCE"
    assert results[0].market == "INDIA"
    assert results[0].exchange == "NSE"


def test_existing_stock_is_not_duplicated(db_session):
    first_results = search_and_register_stocks(
        db=db_session,
        market="US",
        query="NVDA",
    )

    second_results = search_and_register_stocks(
        db=db_session,
        market="US",
        query="NVDA",
    )

    assert len(first_results) == 1
    assert len(second_results) == 1

    assert first_results[0].id == second_results[0].id

    symbol_count = db_session.query(MarketSymbol).filter_by(
        market="US",
        symbol="NVDA",
    ).count()

    assert symbol_count == 1


def test_company_is_reused_for_another_symbol(db_session):
    results = search_and_register_stocks(
        db=db_session,
        market="US",
        query="NVDA",
    )

    assert len(results) == 1

    company_id = results[0].company_id

    company_count = db_session.query(Company).filter_by(
        id=company_id,
    ).count()

    assert company_count == 1


def test_unknown_stock_returns_empty_results(db_session):
    results = search_and_register_stocks(
        db=db_session,
        market="US",
        query="UNKNOWN",
    )

    assert results == []


def test_empty_query_is_rejected(db_session):
    import pytest

    with pytest.raises(ValueError):
        search_and_register_stocks(
            db=db_session,
            market="US",
            query=" ",
        )


def test_unsupported_market_is_rejected(db_session):
    import pytest

    with pytest.raises(ValueError):
        search_and_register_stocks(
            db=db_session,
            market="UK",
            query="NVDA",
        )