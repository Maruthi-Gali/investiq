from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.integrations.exceptions import MarketDataProviderError
from backend.app.schemas import (
    HistoricalPriceIngestionRequest,
    HistoricalPriceIngestionResponse,
)
from backend.app.services import market_data as market_data_service


router = APIRouter(
    prefix="/api/v1/market-data",
    tags=["Market Data"],
)


@router.post(
    "/ingest/{market_symbol_id}",
    response_model=HistoricalPriceIngestionResponse,
    status_code=status.HTTP_200_OK,
)
def ingest_historical_market_data(
    market_symbol_id: UUID,
    request: HistoricalPriceIngestionRequest,
    db: Session = Depends(get_db),
):
    """
    Retrieve and store historical market prices for a stock.
    """

    try:
        result = market_data_service.ingest_historical_prices(
            db=db,
            market_symbol_id=market_symbol_id,
            start_date=request.start_date,
            end_date=request.end_date,
        )

        return result

    except ValueError as exc:
        message = str(exc)

        if message == "Market symbol not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=message,
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=message,
        ) from exc

    except MarketDataProviderError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Market data provider request failed.",
        ) from exc