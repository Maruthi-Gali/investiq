from abc import ABC, abstractmethod
from datetime import date

from backend.app.integrations.market_data.schemas import (
    NormalizedPriceData,
)


class MarketDataProvider(ABC):
    """
    Abstract interface for historical market-data providers.

    Every market-data provider must implement the methods
    defined by this interface.
    """

    @abstractmethod
    def get_historical_prices(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
    ) -> list[NormalizedPriceData]:
        """
        Retrieve historical prices for a stock.

        Args:
            symbol: Stock ticker symbol.
            start_date: Beginning of requested date range.
            end_date: End of requested date range.

        Returns:
            A list of normalized historical price records.
        """
        raise NotImplementedError