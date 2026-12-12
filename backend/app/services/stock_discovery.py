import logging

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.integrations.stock_discovery.factory import (
    get_stock_discovery_provider,
)
from backend.app.integrations.stock_discovery.schemas import (
    DiscoveredStock,
)
from backend.app.models import Company, MarketSymbol


logger = logging.getLogger(__name__)


def get_existing_market_symbol(
    db: Session,
    market: str,
    exchange: str,
    symbol: str,
) -> MarketSymbol | None:
    """
    Find an existing market symbol in the database.
    """

    statement = select(MarketSymbol).where(
        MarketSymbol.market == market,
        MarketSymbol.exchange == exchange,
        MarketSymbol.symbol == symbol,
    )

    return db.scalar(statement)


def register_discovered_stock(
    db: Session,
    stock: DiscoveredStock,
) -> MarketSymbol:
    """
    Register a verified discovered stock.

    Reuse an existing company when possible.
    Avoid duplicate market symbols.
    """

    existing_symbol = get_existing_market_symbol(
        db=db,
        market=stock.market,
        exchange=stock.exchange,
        symbol=stock.symbol,
    )

    if existing_symbol:
        return existing_symbol

    try:
        company_statement = select(Company).where(
            Company.name == stock.company_name,
            Company.country_code == stock.country_code,
        )

        company = db.scalar(company_statement)

        if company is None:
            company = Company(
                name=stock.company_name,
                country_code=stock.country_code,
                sector=stock.sector,
                industry=stock.industry,
                website=stock.website,
            )

            db.add(company)
            db.flush()

        market_symbol = MarketSymbol(
            company_id=company.id,
            market=stock.market,
            exchange=stock.exchange,
            symbol=stock.symbol,
            currency=stock.currency,
        )

        db.add(market_symbol)
        db.commit()
        db.refresh(market_symbol)

        logger.info(
            "Registered discovered stock: %s (%s/%s)",
            stock.symbol,
            stock.market,
            stock.exchange,
        )

        return market_symbol

    except IntegrityError:
        db.rollback()

        # Another request may have registered the same symbol.
        existing_symbol = get_existing_market_symbol(
            db=db,
            market=stock.market,
            exchange=stock.exchange,
            symbol=stock.symbol,
        )

        if existing_symbol:
            return existing_symbol

        raise

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database error registering stock: %s",
            stock.symbol,
        )

        raise


def search_and_register_stocks(
    db: Session,
    market: str,
    query: str,
) -> list[MarketSymbol]:
    """
    Search the database first.

    If no existing symbol matches, use the configured
    discovery provider and register verified results.
    """

    market = market.strip().upper()
    query = query.strip()

    if not query:
        raise ValueError("Stock search query cannot be empty.")

    if market not in {"INDIA", "US"}:
        raise ValueError(f"Unsupported market: {market}")

    # First check whether the query is an existing ticker.
    statement = select(MarketSymbol).where(
        MarketSymbol.market == market,
        MarketSymbol.symbol == query.upper(),
    )

    existing_symbols = list(db.scalars(statement).all())

    if existing_symbols:
        return existing_symbols

    # Search the configured external discovery provider.
    provider = get_stock_discovery_provider(market)

    discovered_stocks = provider.search_stock(query)

    results = []

    for stock in discovered_stocks:
        if not stock.verified:
            continue

        registered_stock = register_discovered_stock(
            db=db,
            stock=stock,
        )

        results.append(registered_stock)

    return results