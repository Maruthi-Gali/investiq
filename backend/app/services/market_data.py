from backend.app.integrations.market_data.schemas import (
    NormalizedPriceData,
)
import logging
from datetime import date
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.integrations.exceptions import MarketDataProviderError
from backend.app.integrations.market_data.factory import (
    get_market_data_provider,
)
from backend.app.models import DataSource, MarketSymbol, PriceHistory

logger = logging.getLogger(__name__)


def get_market_symbol_for_ingestion(
    db: Session,
    market_symbol_id: UUID,
) -> MarketSymbol:
    """
    Retrieve the stock symbol requested for historical ingestion.
    """

    market_symbol = db.get(MarketSymbol, market_symbol_id)

    if market_symbol is None:
        raise ValueError("Market symbol not found.")

    return market_symbol


def get_or_create_data_source(
    db: Session,
    market: str,
) -> DataSource:
    """
    Retrieve or register the mock market-data source.
    """

    source_name = f"MOCK_{market}"

    statement = select(DataSource).where(
        DataSource.name == source_name
    )

    data_source = db.scalar(statement)

    if data_source is not None:
        return data_source

    data_source = DataSource(
        name=source_name,
        provider_type="MARKET_DATA",
        base_url=None,
        market=market,
        is_active=True,
    )

    db.add(data_source)
    db.flush()

    logger.info(
        "Registered market-data source: %s",
        source_name,
    )

    return data_source


def get_existing_trading_dates(
    db: Session,
    market_symbol_id: UUID,
    start_date: date,
    end_date: date,
) -> set[date]:
    """
    Retrieve trading dates already stored for a stock.
    """

    statement = select(PriceHistory.trading_date).where(
        PriceHistory.market_symbol_id == market_symbol_id,
        PriceHistory.trading_date >= start_date,
        PriceHistory.trading_date <= end_date,
    )

    existing_dates = db.scalars(statement).all()

    return set(existing_dates)


def insert_historical_prices(
    db: Session,
    market_symbol: MarketSymbol,
    data_source: DataSource,
    prices: list[NormalizedPriceData],
    start_date: date,
    end_date: date,
) -> tuple[int, int]:
    """
    Insert new historical prices and skip existing trading dates.

    Returns:
        Tuple containing (inserted_count, skipped_count).
    """

    existing_dates = get_existing_trading_dates(
        db,
        market_symbol.id,
        start_date,
        end_date,
    )

    new_records = []

    for price in prices:
        if price.trading_date in existing_dates:
            continue

        new_records.append(
            PriceHistory(
                market_symbol_id=market_symbol.id,
                trading_date=price.trading_date,
                open_price=price.open_price,
                high_price=price.high_price,
                low_price=price.low_price,
                close_price=price.close_price,
                adjusted_close=price.adjusted_close,
                volume=price.volume,
                data_source_id=data_source.id,
            )
        )

        existing_dates.add(price.trading_date)

    skipped_count = len(prices) - len(new_records)

    if new_records:
        db.add_all(new_records)

    logger.info(
        "Prepared historical price batch: symbol=%s, "
        "inserted=%s, skipped=%s",
        market_symbol.symbol,
        len(new_records),
        skipped_count,
    )

    return len(new_records), skipped_count


def ingest_historical_prices(
    db: Session,
    market_symbol_id: UUID,
    start_date: date,
    end_date: date,
) -> dict:
    """
    Retrieve and store historical prices for a market symbol.
    """

    if start_date > end_date:
        raise ValueError(
            "start_date cannot be later than end_date."
        )

    try:
        # 1. Retrieve the stock from PostgreSQL.
        market_symbol = get_market_symbol_for_ingestion(
            db,
            market_symbol_id,
        )

        # 2. Select the appropriate market-data provider.
        provider = get_market_data_provider(
            market_symbol.market,
        )

        # 3. Retrieve historical prices.
        prices = provider.get_historical_prices(
            symbol=market_symbol.symbol,
            start_date=start_date,
            end_date=end_date,
        )

        # 4. Validate that the provider returned data
        #    within the requested date range.
        for price in prices:
            if not start_date <= price.trading_date <= end_date:
                raise ValueError(
                    "Provider returned data outside the "
                    "requested date range."
                )

        # 5. Register or retrieve the data source.
        data_source = get_or_create_data_source(
            db,
            market_symbol.market,
        )

        # 6. Insert new records and skip duplicates.
        inserted_count, skipped_count = insert_historical_prices(
            db=db,
            market_symbol=market_symbol,
            data_source=data_source,
            prices=prices,
            start_date=start_date,
            end_date=end_date,
        )

        # 7. Commit the entire transaction.
        db.commit()

        result = {
            "market_symbol_id": str(market_symbol.id),
            "symbol": market_symbol.symbol,
            "market": market_symbol.market,
            "data_source": data_source.name,
            "records_retrieved": len(prices),
            "records_inserted": inserted_count,
            "records_skipped": skipped_count,
            "start_date": start_date,
            "end_date": end_date,
            "status": "completed",
        }

        logger.info(
            "Historical price ingestion completed: "
            "symbol=%s, retrieved=%s, inserted=%s, skipped=%s",
            market_symbol.symbol,
            len(prices),
            inserted_count,
            skipped_count,
        )

        return result

    except (ValueError, MarketDataProviderError):
        db.rollback()
        raise

    except (IntegrityError, SQLAlchemyError):
        db.rollback()
        logger.exception(
            "Database error during historical price ingestion"
        )
        raise

    except Exception:
        db.rollback()
        logger.exception(
            "Unexpected error during historical price ingestion"
        )
        raise