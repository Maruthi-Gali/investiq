from datetime import date
from decimal import Decimal

from backend.app.integrations.market_data.base import (
    MarketDataProvider,
)
from backend.app.integrations.market_data.india import (
    IndiaMarketDataProvider,
)
from backend.app.integrations.market_data.us import (
    USMarketDataProvider,
)
from backend.app.integrations.market_data.schemas import (
    NormalizedPriceData,
)


def test_india_provider_implements_interface():
    provider = IndiaMarketDataProvider()

    assert isinstance(provider, MarketDataProvider)


def test_us_provider_implements_interface():
    provider = USMarketDataProvider()

    assert isinstance(provider, MarketDataProvider)


def test_india_provider_returns_normalized_data():
    provider = IndiaMarketDataProvider()

    result = provider.get_historical_prices(
        symbol="RELIANCE",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 31),
    )

    assert len(result) == 1
    assert isinstance(result[0], NormalizedPriceData)
    assert result[0].close_price == Decimal("2480.75")


def test_us_provider_returns_normalized_data():
    provider = USMarketDataProvider()

    result = provider.get_historical_prices(
        symbol="NVDA",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 31),
    )

    assert len(result) == 1
    assert isinstance(result[0], NormalizedPriceData)
    assert result[0].close_price == Decimal("153.80")


def test_india_provider_filters_date_range():
    provider = IndiaMarketDataProvider()

    result = provider.get_historical_prices(
        symbol="RELIANCE",
        start_date=date(2026, 12, 11),
        end_date=date(2026, 12, 31),
    )

    assert result == []


def test_us_provider_filters_date_range():
    provider = USMarketDataProvider()

    result = provider.get_historical_prices(
        symbol="NVDA",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 9),
    )

    assert result == []