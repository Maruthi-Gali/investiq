import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas import (
    PriceHistoryCreate,
    PriceHistoryUpdate,
    PriceHistoryResponse,
)
from backend.app.services import price_history as price_history_service


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/price-history",
    tags=["Price History"],
)


@router.post(
    "/",
    response_model=PriceHistoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_price_history(
    price_history: PriceHistoryCreate,
    db: Session = Depends(get_db),
):
    try:
        return price_history_service.create_price_history(
            db,
            price_history,
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "A price history record already exists for this "
                "market symbol and trading date, or a referenced "
                "record does not exist."
            ),
        )

    except SQLAlchemyError:
        logger.exception("Failed to create price history")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create price history.",
        )


@router.get(
    "/",
    response_model=list[PriceHistoryResponse],
)
def get_price_histories(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        return price_history_service.get_price_histories(
            db,
            skip=skip,
            limit=limit,
        )

    except SQLAlchemyError:
        logger.exception("Failed to retrieve price histories")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve price histories.",
        )


@router.get(
    "/{price_history_id}",
    response_model=PriceHistoryResponse,
)
def get_price_history(
    price_history_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        price_history = price_history_service.get_price_history(
            db,
            price_history_id,
        )

        if price_history is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Price history record not found.",
            )

        return price_history

    except HTTPException:
        raise

    except SQLAlchemyError:
        logger.exception("Failed to retrieve price history")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve price history.",
        )


@router.put(
    "/{price_history_id}",
    response_model=PriceHistoryResponse,
)
def update_price_history(
    price_history_id: UUID,
    price_history_update: PriceHistoryUpdate,
    db: Session = Depends(get_db),
):
    try:
        db_price_history = price_history_service.get_price_history(
            db,
            price_history_id,
        )

        if db_price_history is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Price history record not found.",
            )

        return price_history_service.update_price_history(
            db,
            db_price_history,
            price_history_update,
        )

    except HTTPException:
        raise

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "A price history record already exists for this "
                "market symbol and trading date, or a referenced "
                "record does not exist."
            ),
        )

    except SQLAlchemyError:
        logger.exception("Failed to update price history")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update price history.",
        )


@router.delete(
    "/{price_history_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_price_history(
    price_history_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        db_price_history = price_history_service.get_price_history(
            db,
            price_history_id,
        )

        if db_price_history is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Price history record not found.",
            )

        price_history_service.delete_price_history(
            db,
            db_price_history,
        )

    except HTTPException:
        raise

    except SQLAlchemyError:
        logger.exception("Failed to delete price history")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete price history.",
        )