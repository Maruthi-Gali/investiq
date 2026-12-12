from abc import ABC, abstractmethod

from backend.app.integrations.stock_discovery.schemas import (
    DiscoveredStock,
)


class StockDiscoveryProvider(ABC):
    """
    Abstract interface for stock discovery providers.
    """

    @abstractmethod
    def search_stock(self, query: str) -> list[DiscoveredStock]:
        """
        Search for stocks using a company name or ticker.
        """
        raise NotImplementedError