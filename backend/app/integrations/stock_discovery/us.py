from backend.app.integrations.stock_discovery.base import (
    StockDiscoveryProvider,
)
from backend.app.integrations.stock_discovery.schemas import (
    DiscoveredStock,
)


class USStockDiscoveryProvider(StockDiscoveryProvider):
    """
    Mock stock discovery provider for US equities.
    """

    def search_stock(self, query: str) -> list[DiscoveredStock]:
        query = query.strip().upper()

        mock_stocks = [
            DiscoveredStock(
                company_name="NVIDIA Corporation",
                country_code="US",
                sector="Technology",
                industry="Semiconductors",
                website="https://www.nvidia.com",
                market="US",
                exchange="NASDAQ",
                symbol="NVDA",
                currency="USD",
                verified=True,
                provider="MOCK_US",
            ),
            DiscoveredStock(
                company_name="Microsoft Corporation",
                country_code="US",
                sector="Technology",
                industry="Software",
                website="https://www.microsoft.com",
                market="US",
                exchange="NASDAQ",
                symbol="MSFT",
                currency="USD",
                verified=True,
                provider="MOCK_US",
            ),
            DiscoveredStock(
                company_name="Apple Inc.",
                country_code="US",
                sector="Technology",
                industry="Consumer Electronics",
                website="https://www.apple.com",
                market="US",
                exchange="NASDAQ",
                symbol="AAPL",
                currency="USD",
                verified=True,
                provider="MOCK_US",
            ),
        ]

        return [
            stock
            for stock in mock_stocks
            if query in stock.company_name.upper()
            or query == stock.symbol
        ]