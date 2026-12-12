from backend.app.core.config import get_settings

from backend.app.integrations.stock_discovery.base import (
    StockDiscoveryProvider,
)
from backend.app.integrations.stock_discovery.india import (
    IndiaStockDiscoveryProvider,
)
from backend.app.integrations.stock_discovery.us import (
    USStockDiscoveryProvider,
)


def get_stock_discovery_provider(
    market: str,
) -> StockDiscoveryProvider:
    """
    Return the configured stock discovery provider.
    """

    settings = get_settings()
    market = market.strip().upper()

    if market == "INDIA":
        provider_name = settings.INDIA_STOCK_DISCOVERY_PROVIDER

        if provider_name.strip().upper() == "MOCK":
            return IndiaStockDiscoveryProvider()

    elif market == "US":
        provider_name = settings.US_STOCK_DISCOVERY_PROVIDER

        if provider_name.strip().upper() == "MOCK":
            return USStockDiscoveryProvider()

    else:
        raise ValueError(f"Unsupported market: {market}")

    raise ValueError(
        f"Unsupported {market} stock discovery provider: "
        f"{provider_name}"
    )