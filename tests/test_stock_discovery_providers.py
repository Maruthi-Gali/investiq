from backend.app.integrations.stock_discovery.india import (
    IndiaStockDiscoveryProvider,
)
from backend.app.integrations.stock_discovery.us import (
    USStockDiscoveryProvider,
)


def test_us_provider_search_by_ticker():
    provider = USStockDiscoveryProvider()

    results = provider.search_stock("NVDA")

    assert len(results) == 1
    assert results[0].symbol == "NVDA"
    assert results[0].company_name == "NVIDIA Corporation"


def test_us_provider_search_by_company_name():
    provider = USStockDiscoveryProvider()

    results = provider.search_stock("NVIDIA")

    assert len(results) == 1
    assert results[0].symbol == "NVDA"


def test_india_provider_search_by_ticker():
    provider = IndiaStockDiscoveryProvider()

    results = provider.search_stock("RELIANCE")

    assert len(results) == 1
    assert results[0].symbol == "RELIANCE"


def test_india_provider_search_by_company_name():
    provider = IndiaStockDiscoveryProvider()

    results = provider.search_stock("Infosys")

    assert len(results) == 1
    assert results[0].symbol == "INFY"


def test_unknown_stock_returns_empty_results():
    us_provider = USStockDiscoveryProvider()
    india_provider = IndiaStockDiscoveryProvider()

    assert us_provider.search_stock("UNKNOWN") == []
    assert india_provider.search_stock("UNKNOWN") == []


def test_discovered_stocks_are_verified():
    providers = [
        USStockDiscoveryProvider(),
        IndiaStockDiscoveryProvider(),
    ]

    for provider in providers:
        results = provider.search_stock("")

        assert results
        assert all(stock.verified for stock in results)