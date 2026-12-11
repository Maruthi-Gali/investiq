import logging
import uuid

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.models import PriceHistory
from backend.app.schemas import (
    PriceHistoryCreate,
    PriceHistoryUpdate,
)

logger = logging.getLogger(__name__)


def create_price_history(
    db: Session,
    price_history: PriceHistoryCreate,
) -> PriceHistory:
    db_price_history = PriceHistory(**price_history.model_dump())

    try:
        db.add(db_price_history)
        db.commit()
        db.refresh(db_price_history)

        logger.info(
            "Created price history: symbol=%s, date=%s, id=%s",
            db_price_history.market_symbol_id,
            db_price_history.trading_date,
            db_price_history.id,
        )

        return db_price_history

    except IntegrityError:
        db.rollback()
        logger.warning(
            "Integrity error while creating price history: "
            "symbol=%s, date=%s",
            price_history.market_symbol_id,
            price_history.trading_date,
        )
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while creating price history")
        raise


def get_price_history(
    db: Session,
    price_history_id: uuid.UUID,
) -> PriceHistory | None:
    return db.get(PriceHistory, price_history_id)


def get_price_histories(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[PriceHistory]:
    return (
        db.query(PriceHistory)
        .order_by(PriceHistory.trading_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_price_history(
    db: Session,
    db_price_history: PriceHistory,
    price_history_update: PriceHistoryUpdate,
) -> PriceHistory:

    update_data = price_history_update.model_dump(
        exclude_unset=True
    )

    # Combine existing values with the requested updates.
    # This ensures the complete OHLC range is validated.
    merged_data = {
        "market_symbol_id": db_price_history.market_symbol_id,
        "trading_date": db_price_history.trading_date,
        "open_price": db_price_history.open_price,
        "high_price": db_price_history.high_price,
        "low_price": db_price_history.low_price,
        "close_price": db_price_history.close_price,
        "adjusted_close": db_price_history.adjusted_close,
        "volume": db_price_history.volume,
        "data_source_id": db_price_history.data_source_id,
    }

    merged_data.update(update_data)

    # Reuse the create schema to validate the final record.
    try:
        PriceHistoryCreate.model_validate(merged_data)
    except ValidationError as exc:
        raise ValueError(str(exc)) from exc

    for field, value in update_data.items():
        setattr(db_price_history, field, value)

    try:
        db.commit()
        db.refresh(db_price_history)

        logger.info(
            "Updated price history: %s",
            db_price_history.id,
        )

        return db_price_history

    except IntegrityError:
        db.rollback()
        logger.warning(
            "Integrity error while updating price history: %s",
            db_price_history.id,
        )
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while updating price history")
        raise


def delete_price_history(
    db: Session,
    db_price_history: PriceHistory,
) -> None:
    try:
        logger.info(
            "Deleting price history: %s",
            db_price_history.id,
        )

        db.delete(db_price_history)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while deleting price history")
        raise