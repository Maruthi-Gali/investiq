from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from backend.app.exceptions.handlers import (
    http_exception_handler,
    validation_exception_handler,
)
from backend.app.api.routes import (
    health,
    companies,
    market_symbols,
    data_sources,
    price_history,
    market_data,
    stock_discovery,
    financial_metrics,
    quantitative_analysis,
    documents,
)
from backend.app.core.config import get_settings
import logging

from contextlib import asynccontextmanager

from backend.app.core.logging_config import setup_logging

from backend.app.integrations.embeddings.mock import MockEmbeddingProvider
from backend.app.integrations.vector_store.qdrant_store import QdrantVectorStore


setup_logging()

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("InvestIQ application starting")

    settings = get_settings()

    app.state.embedding_provider = MockEmbeddingProvider(
        dimensions=settings.QDRANT_VECTOR_SIZE
    )

    app.state.vector_store = QdrantVectorStore(
        storage_path=settings.QDRANT_STORAGE_PATH
    )

    try:
        yield
    finally:
        app.state.vector_store.close()
        logger.info("InvestIQ application shutting down")


settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI-powered investment research platform "
        "for Indian and US stock markets."
    ),
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

app.add_exception_handler(
    StarletteHTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    RequestValidationError,
    validation_exception_handler,
)

app.include_router(health.router)
app.include_router(companies.router)
app.include_router(market_symbols.router)
app.include_router(data_sources.router)
app.include_router(price_history.router)
app.include_router(market_data.router)
app.include_router(
    stock_discovery.router,
    prefix="/api/v1/stock-discovery",
    tags=["Stock Discovery"],
)
app.include_router(financial_metrics.router)
app.include_router(quantitative_analysis.router)
app.include_router(documents.router)


@app.get("/", tags=["General"])
def home():
    return {
        "message": f"Welcome to {settings.APP_NAME}!",
        "status": "running",
        "markets": ["India", "US"],
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV
    }