from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class HistoricalPriceIngestionRequest(BaseModel):
    start_date: date
    end_date: date

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.start_date > self.end_date:
            raise ValueError(
                "start_date cannot be later than end_date."
            )

        return self


class HistoricalPriceIngestionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    market_symbol_id: str
    symbol: str
    market: str
    data_source: str
    records_retrieved: int = Field(ge=0)
    records_inserted: int = Field(ge=0)
    records_skipped: int = Field(ge=0)
    start_date: date
    end_date: date
    status: str