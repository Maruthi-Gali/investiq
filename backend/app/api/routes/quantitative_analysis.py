from datetime import date, timedelta
from uuid import UUID
import logging

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas import QuantitativeAnalysisResponse
from backend.app.services import market_symbol as market_symbol_service
from backend.app.services import quantitative_analysis as analysis_service


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/quantitative-analysis",
    tags=["Quantitative Analysis"],
)


@router.get(
    "/{market_symbol_id}",
    response_model=QuantitativeAnalysisResponse,
)
def get_quantitative_analysis(
    market_symbol_id: UUID,
    start_date: date | None = None,
    end_date: date | None = None,
    moving_average_window: int = Query(default=20, ge=1, le=252),
    average_volume_window: int = Query(default=20, ge=1, le=252),
    db: Session = Depends(get_db),
):
    try:
        if start_date and end_date and start_date > end_date:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="start_date cannot be later than end_date.",
            )

        market_symbol = (
            market_symbol_service.get_market_symbol_by_id(
                db,
                market_symbol_id,
            )
        )

        if market_symbol is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Market symbol not found.",
            )

        analysis_end_date = end_date or date.today()

        prices = analysis_service.get_historical_prices(
            db,
            market_symbol_id,
            start_date=start_date,
            end_date=end_date,
        )

        if not prices:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No historical price data found.",
            )

        # Retrieve a separate 52-week price history.
        week_52_start = analysis_end_date - timedelta(weeks=52)

        week_52_prices = analysis_service.get_historical_prices(
            db,
            market_symbol_id,
            start_date=week_52_start,
            end_date=analysis_end_date,
        )

        daily_returns = analysis_service.calculate_daily_returns(prices)

        return QuantitativeAnalysisResponse(
            market_symbol_id=market_symbol_id,
            start_date=prices[0].trading_date,
            end_date=prices[-1].trading_date,
            total_trading_days=len(prices),
            daily_returns=daily_returns,
            cumulative_return=(
                analysis_service.calculate_cumulative_return(prices)
            ),
            annualized_volatility=(
                analysis_service.calculate_annualized_volatility(prices)
            ),
            moving_average=(
                analysis_service.calculate_moving_average(
                    prices,
                    moving_average_window,
                )
            ),
            moving_average_window=moving_average_window,
            week_52_high=(
                analysis_service.calculate_52_week_high(week_52_prices)
            ),
            week_52_low=(
                analysis_service.calculate_52_week_low(week_52_prices)
            ),
            average_volume=(
                analysis_service.calculate_average_volume(
                    prices,
                    average_volume_window,
                )
            ),
            average_volume_window=average_volume_window,
            maximum_drawdown=(
                analysis_service.calculate_max_drawdown(prices)
            ),
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        )

    except SQLAlchemyError:
        logger.exception(
            "Failed to calculate quantitative analysis: market_symbol_id=%s",
            market_symbol_id,
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate quantitative analysis.",
        )