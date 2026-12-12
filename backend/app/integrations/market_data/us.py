from datetime import date
from decimal import Decimal

from backend.app.integrations.market_data.base import (
    MarketDataProvider,
)
from backend.app.integrations.market_data.schemas import (
    NormalizedPriceData,
)


class USMarketDataProvider(MarketDataProvider):
    """
    Mock market-data provider for US equities.

    This implementation will later be replaced with
    a real US financial-data API integration.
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
                open_price=Decimal("150.25"),
                high_price=Decimal("155.50"),
                low_price=Decimal("149.75"),
                close_price=Decimal("153.80"),
                adjusted_close=None,
                volume=2500000,
            ),
        ]

        return [
            price
            for price in mock_data
            if start_date <= price.trading_date <= end_date
        ]