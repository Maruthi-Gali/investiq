import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas import (
    FinancialMetricCreate,
    FinancialMetricUpdate,
    FinancialMetricResponse,
)
from backend.app.services import financial_metric as financial_metric_service


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/financial-metrics",
    tags=["Financial Metrics"],
)


@router.post(
    "/",
    response_model=FinancialMetricResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_financial_metric(
    financial_metric: FinancialMetricCreate,
    db: Session = Depends(get_db),
):
    try:
        return financial_metric_service.create_financial_metric(
            db,
            financial_metric,
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=(
                "A financial metric already exists for this company, "
                "metric name, period type, and period end date, "
                "or a referenced record does not exist."
            ),
        )

    except SQLAlchemyError:
        logger.exception("Failed to create financial metric")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create financial metric.",
        )


@router.get(
    "/",
    response_model=list[FinancialMetricResponse],
)
def get_financial_metrics(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    company_id: UUID | None = None,
    metric_name: str | None = None,
    period_type: str | None = None,
    db: Session = Depends(get_db),
):
    try:
        return financial_metric_service.get_financial_metrics(
            db,
            skip=skip,
            limit=limit,
            company_id=company_id,
            metric_name=metric_name,
            period_type=period_type,
        )

    except SQLAlchemyError:
        logger.exception("Failed to retrieve financial metrics")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve financial metrics.",
        )


@router.get(
    "/{financial_metric_id}",
    response_model=FinancialMetricResponse,
)
def get_financial_metric(
    financial_metric_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        financial_metric = (
            financial_metric_service.get_financial_metric(
                db,
                financial_metric_id,
            )
        )

        if financial_metric is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Financial metric not found.",
            )

        return financial_metric

    except HTTPException:
        raise

    except SQLAlchemyError:
        logger.exception("Failed to retrieve financial metric")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve financial metric.",
        )


@router.put(
    "/{financial_metric_id}",
    response_model=FinancialMetricResponse,
)
def update_financial_metric(
    financial_metric_id: UUID,
    financial_metric_update: FinancialMetricUpdate,
    db: Session = Depends(get_db),
):
    try:
        db_financial_metric = (
            financial_metric_service.get_financial_metric(
                db,
                financial_metric_id,
            )
        )

        if db_financial_metric is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Financial metric not found.",
            )

        return financial_metric_service.update_financial_metric(
            db,
            db_financial_metric,
            financial_metric_update,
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
            detail="A conflicting financial metric already exists.",
        )

    except SQLAlchemyError:
        logger.exception("Failed to update financial metric")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update financial metric.",
        )


@router.delete(
    "/{financial_metric_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_financial_metric(
    financial_metric_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        db_financial_metric = (
            financial_metric_service.get_financial_metric(
                db,
                financial_metric_id,
            )
        )

        if db_financial_metric is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Financial metric not found.",
            )

        financial_metric_service.delete_financial_metric(
            db,
            db_financial_metric,
        )

    except HTTPException:
        raise

    except SQLAlchemyError:
        logger.exception("Failed to delete financial metric")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete financial metric.",
        )