from datetime import date
from decimal import Decimal

from backend.app.integrations.market_data.base import (
    MarketDataProvider,
)
from backend.app.integrations.market_data.schemas import (
    NormalizedPriceData,
)


class IndiaMarketDataProvider(MarketDataProvider):
    """
    Mock market-data provider for Indian equities.

    This implementation will later be replaced with
    a real Indian financial-data API integration.
    """

    def get_historical_prices(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
    ) -> list[NormalizedPriceData]:

        mock_data = [
            NormalizedPriceData(
                trading_date=date(2026, 12, 10),
                open_price=Decimal("2450.50"),
                high_price=Decimal("2500.00"),
                low_price=Decimal("2430.00"),
                close_price=Decimal("2480.75"),
                adjusted_close=None,
                volume=150000,
            ),
        ]

        return [
            price
            for price in mock_data
            if start_date <= price.trading_date <= end_date
        ]