from backend.app.core.config import get_settings

from backend.app.integrations.market_data.base import (
    MarketDataProvider,
)
from backend.app.integrations.market_data.india import (
    IndiaMarketDataProvider,
)
from backend.app.integrations.market_data.us import (
    USMarketDataProvider,
)


def get_market_data_provider(
    market: str,
) -> MarketDataProvider:
    """
    Return the configured market-data provider.

    Args:
        market: Supported market (INDIA or US).

    Returns:
        Configured market-data provider instance.
    """

    settings = get_settings()
    market = market.strip().upper()

    if market == "INDIA":
        provider_name = settings.INDIA_MARKET_DATA_PROVIDER

        if provider_name == "MOCK":
            return IndiaMarketDataProvider()

    elif market == "US":
        provider_name = settings.US_MARKET_DATA_PROVIDER

        if provider_name == "MOCK":
            return USMarketDataProvider()

    else:
        raise ValueError(
            f"Unsupported market: {market}"
        )

    raise ValueError(
        f"Unsupported {market} market-data provider: "
        f"{provider_name}"
    )