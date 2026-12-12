class MarketDataProviderError(Exception):
    """Base exception for market-data provider failures."""


class ProviderAuthenticationError(MarketDataProviderError):
    """Raised when provider authentication fails."""


class ProviderRateLimitError(MarketDataProviderError):
    """Raised when provider rate limits are exceeded."""


class ProviderConnectionError(MarketDataProviderError):
    """Raised when the provider cannot be reached."""


class ProviderResponseError(MarketDataProviderError):
    """Raised when the provider returns an invalid response."""


class SymbolNotFoundError(MarketDataProviderError):
    """Raised when the requested symbol cannot be found."""


class HistoricalDataNotFoundError(MarketDataProviderError):
    """Raised when no historical data is available."""