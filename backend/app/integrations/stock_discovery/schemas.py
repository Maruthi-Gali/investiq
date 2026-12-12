from pydantic import BaseModel, ConfigDict, Field, model_validator


class DiscoveredStock(BaseModel):
    """
    Normalized stock information returned by discovery providers.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    company_name: str = Field(min_length=2, max_length=150)
    country_code: str = Field(min_length=2, max_length=2)
    sector: str | None = None
    industry: str | None = None
    website: str | None = None

    market: str
    exchange: str = Field(min_length=2, max_length=50)
    symbol: str = Field(min_length=1, max_length=30)
    currency: str

    verified: bool
    provider: str = Field(min_length=2, max_length=100)

    @model_validator(mode="after")
    def validate_stock_information(self):
        self.country_code = self.country_code.upper()
        self.market = self.market.upper()
        self.exchange = self.exchange.upper()
        self.symbol = self.symbol.upper()
        self.currency = self.currency.upper()

        if self.market not in {"INDIA", "US"}:
            raise ValueError("Unsupported market.")

        if self.currency not in {"INR", "USD"}:
            raise ValueError("Unsupported currency.")

        if self.market == "INDIA" and self.currency != "INR":
            raise ValueError("Indian stocks must use INR.")

        if self.market == "US" and self.currency != "USD":
            raise ValueError("US stocks must use USD.")

        if not self.verified:
            raise ValueError("Unverified stocks cannot be accepted.")

        return self