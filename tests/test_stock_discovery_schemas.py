import pytest
from pydantic import ValidationError

from backend.app.integrations.stock_discovery.schemas import (
    DiscoveredStock,
)


def create_stock(**overrides):
    data = {
        "company_name": "NVIDIA Corporation",
        "country_code": "US",
        "sector": "Technology",
        "industry": "Semiconductors",
        "website": "https://www.nvidia.com",
        "market": "US",
        "exchange": "NASDAQ",
        "symbol": "NVDA",
        "currency": "USD",
        "verified": True,
        "provider": "MOCK_US",
    }

    data.update(overrides)
    return data


def test_valid_discovered_stock():
    stock = DiscoveredStock(**create_stock())

    assert stock.symbol == "NVDA"
    assert stock.market == "US"
    assert stock.currency == "USD"


def test_stock_fields_are_normalized():
    stock = DiscoveredStock(
        **create_stock(
            country_code="us",
            market="us",
            exchange="nasdaq",
            symbol="nvda",
            currency="usd",
        )
    )

    assert stock.country_code == "US"
    assert stock.market == "US"
    assert stock.exchange == "NASDAQ"
    assert stock.symbol == "NVDA"
    assert stock.currency == "USD"


def test_unverified_stock_is_rejected():
    with pytest.raises(ValidationError):
        DiscoveredStock(**create_stock(verified=False))


def test_unsupported_market_is_rejected():
    with pytest.raises(ValidationError):
        DiscoveredStock(**create_stock(market="UK"))


def test_invalid_currency_is_rejected():
    with pytest.raises(ValidationError):
        DiscoveredStock(**create_stock(currency="EUR"))


def test_indian_stock_with_usd_is_rejected():
    with pytest.raises(ValidationError):
        DiscoveredStock(
            **create_stock(
                country_code="IN",
                market="INDIA",
                exchange="NSE",
                symbol="RELIANCE",
                currency="USD",
            )
        )


def test_us_stock_with_inr_is_rejected():
    with pytest.raises(ValidationError):
        DiscoveredStock(
            **create_stock(currency="INR")
        )