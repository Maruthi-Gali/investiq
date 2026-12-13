import logging
import uuid

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.models import FinancialMetric
from backend.app.schemas import (
    FinancialMetricCreate,
    FinancialMetricUpdate,
)

logger = logging.getLogger(__name__)


def create_financial_metric(
    db: Session,
    financial_metric: FinancialMetricCreate,
) -> FinancialMetric:

    db_financial_metric = FinancialMetric(
        **financial_metric.model_dump()
    )

    try:
        db.add(db_financial_metric)
        db.commit()
        db.refresh(db_financial_metric)

        logger.info(
            "Created financial metric: company=%s, "
            "metric=%s, period=%s, id=%s",
            db_financial_metric.company_id,
            db_financial_metric.metric_name,
            db_financial_metric.period_type,
            db_financial_metric.id,
        )

        return db_financial_metric

    except IntegrityError:
        db.rollback()

        logger.warning(
            "Integrity error while creating financial metric: "
            "company=%s, metric=%s",
            financial_metric.company_id,
            financial_metric.metric_name,
        )
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception(
            "Database error while creating financial metric"
        )
        raise


def get_financial_metric(
    db: Session,
    financial_metric_id: uuid.UUID,
) -> FinancialMetric | None:

    return db.get(FinancialMetric, financial_metric_id)


def get_financial_metrics(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    company_id: uuid.UUID | None = None,
    metric_name: str | None = None,
    period_type: str | None = None,
) -> list[FinancialMetric]:

    query = db.query(FinancialMetric)

    if company_id is not None:
        query = query.filter(
            FinancialMetric.company_id == company_id
        )

    if metric_name is not None:
        query = query.filter(
            FinancialMetric.metric_name == metric_name.upper()
        )

    if period_type is not None:
        query = query.filter(
            FinancialMetric.period_type == period_type.upper()
        )

    return (
        query
        .order_by(FinancialMetric.period_end_date.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_financial_metric(
    db: Session,
    db_financial_metric: FinancialMetric,
    financial_metric_update: FinancialMetricUpdate,
) -> FinancialMetric:

    update_data = financial_metric_update.model_dump(
        exclude_unset=True
    )

    # Merge existing values with requested updates.
    merged_data = {
        "company_id": db_financial_metric.company_id,
        "metric_name": db_financial_metric.metric_name,
        "metric_value": db_financial_metric.metric_value,
        "metric_unit": db_financial_metric.metric_unit,
        "period_type": db_financial_metric.period_type,
        "period_end_date": db_financial_metric.period_end_date,
        "currency": db_financial_metric.currency,
        "data_source_id": db_financial_metric.data_source_id,
    }

    merged_data.update(update_data)

    # Validate the complete updated record.
    try:
        FinancialMetricCreate.model_validate(merged_data)

    except ValidationError as exc:
        raise ValueError(str(exc)) from exc

    for field, value in update_data.items():
        setattr(db_financial_metric, field, value)

    try:
        db.commit()
        db.refresh(db_financial_metric)

        logger.info(
            "Updated financial metric: %s",
            db_financial_metric.id,
        )

        return db_financial_metric

    except IntegrityError:
        db.rollback()

        logger.warning(
            "Integrity error while updating financial metric: %s",
            db_financial_metric.id,
        )
        raise

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database error while updating financial metric"
        )
        raise


def delete_financial_metric(
    db: Session,
    db_financial_metric: FinancialMetric,
) -> None:

    try:
        logger.info(
            "Deleting financial metric: %s",
            db_financial_metric.id,
        )

        db.delete(db_financial_metric)
        db.commit()

    except SQLAlchemyError:
        db.rollback()

        logger.exception(
            "Database error while deleting financial metric"
        )
        raise