import logging
import uuid

from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.models import DataSource
from backend.app.schemas import DataSourceCreate, DataSourceUpdate

logger = logging.getLogger(__name__)


def create_data_source(
    db: Session,
    data_source: DataSourceCreate,
) -> DataSource:
    db_data_source = DataSource(**data_source.model_dump())

    try:
        db.add(db_data_source)
        db.commit()
        db.refresh(db_data_source)

        logger.info(
            "Created data source: %s (%s)",
            db_data_source.name,
            db_data_source.id,
        )

        return db_data_source

    except IntegrityError:
        db.rollback()
        logger.warning(
            "Duplicate data source creation attempted: %s",
            data_source.name,
        )
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while creating data source")
        raise


def get_data_source(
    db: Session,
    data_source_id: uuid.UUID,
) -> DataSource | None:
    return db.get(DataSource, data_source_id)


def get_data_sources(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list[DataSource]:
    return (
        db.query(DataSource)
        .order_by(DataSource.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_data_source(
    db: Session,
    db_data_source: DataSource,
    data_source_update: DataSourceUpdate,
) -> DataSource:
    update_data = data_source_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_data_source, field, value)

    try:
        db.commit()
        db.refresh(db_data_source)

        logger.info(
            "Updated data source: %s (%s)",
            db_data_source.name,
            db_data_source.id,
        )

        return db_data_source

    except IntegrityError:
        db.rollback()
        logger.warning(
            "Integrity error while updating data source: %s",
            db_data_source.id,
        )
        raise

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while updating data source")
        raise


def delete_data_source(
    db: Session,
    db_data_source: DataSource,
) -> None:
    try:
        logger.info(
            "Deleting data source: %s (%s)",
            db_data_source.name,
            db_data_source.id,
        )

        db.delete(db_data_source)
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        logger.exception("Database error while deleting data source")
        raise