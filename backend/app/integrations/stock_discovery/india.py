from backend.app.integrations.stock_discovery.base import (
    StockDiscoveryProvider,
)
from backend.app.integrations.stock_discovery.schemas import (
    DiscoveredStock,
)


class IndiaStockDiscoveryProvider(StockDiscoveryProvider):
    """
    Mock stock discovery provider for Indian equities.
    """

    def search_stock(self, query: str) -> list[DiscoveredStock]:
        query = query.strip().upper()

        mock_stocks = [
            DiscoveredStock(
                company_name="Reliance Industries Limited",
                country_code="IN",
                sector="Energy",
                industry="Oil and Gas",
                website="https://www.ril.com",
                market="INDIA",
                exchange="NSE",
                symbol="RELIANCE",
                currency="INR",
                verified=True,
                provider="MOCK_INDIA",
            ),
            DiscoveredStock(
                company_name="Tata Consultancy Services Limited",
                country_code="IN",
                sector="Technology",
                industry="IT Services",
                website="https://www.tcs.com",
                market="INDIA",
                exchange="NSE",
                symbol="TCS",
                currency="INR",
                verified=True,
                provider="MOCK_INDIA",
            ),
            DiscoveredStock(
                company_name="Infosys Limited",
                country_code="IN",
                sector="Technology",
                industry="IT Services",
                website="https://www.infosys.com",
                market="INDIA",
                exchange="NSE",
                symbol="INFY",
                currency="INR",
                verified=True,
                provider="MOCK_INDIA",
            ),
        ]

        return [
            stock
            for stock in mock_stocks
            if query in stock.company_name.upper()
            or query == stock.symbol
        ]