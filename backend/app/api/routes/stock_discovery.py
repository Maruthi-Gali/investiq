from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas import StockDiscoveryResponse
from backend.app.services.stock_discovery import (
    search_and_register_stocks,
)

router = APIRouter()


@router.get(
    "/search",
    response_model=list[StockDiscoveryResponse],
)
def search_stocks(
    market: str = Query(..., description="INDIA or US"),
    query: str = Query(..., min_length=1, max_length=150),
    db: Session = Depends(get_db),
):
    """
    Search for stocks and register newly discovered stocks.
    """

    try:
        market_symbols = search_and_register_stocks(
            db=db,
            market=market,
            query=query,
        )

        return [
            StockDiscoveryResponse(
                id=symbol.id,
                company_id=symbol.company_id,
                company_name=symbol.company.name,
                market=symbol.market,
                exchange=symbol.exchange,
                symbol=symbol.symbol,
                currency=symbol.currency,
                created_at=symbol.created_at,
            )
            for symbol in market_symbols
        ]

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc