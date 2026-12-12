from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class StockDiscoveryResponse(BaseModel):
    """
    Response containing discovered stock information.
    """

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    company_name: str
    market: str
    exchange: str
    symbol: str
    currency: str
    created_at: datetime