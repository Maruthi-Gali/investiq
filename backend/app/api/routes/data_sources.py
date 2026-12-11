import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas import (
    DataSourceCreate,
    DataSourceUpdate,
    DataSourceResponse,
)
from backend.app.services import data_source as data_source_service


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/data-sources",
    tags=["Data Sources"],
)


@router.post(
    "/",
    response_model=DataSourceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_data_source(
    data_source: DataSourceCreate,
    db: Session = Depends(get_db),
):
    try:
        return data_source_service.create_data_source(
            db,
            data_source,
        )

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A data source with this name already exists.",
        )

    except SQLAlchemyError:
        logger.exception("Failed to create data source")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create data source.",
        )


@router.get(
    "/",
    response_model=list[DataSourceResponse],
)
def get_data_sources(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    try:
        return data_source_service.get_data_sources(
            db,
            skip=skip,
            limit=limit,
        )

    except SQLAlchemyError:
        logger.exception("Failed to retrieve data sources")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve data sources.",
        )


@router.get(
    "/{data_source_id}",
    response_model=DataSourceResponse,
)
def get_data_source(
    data_source_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        data_source = data_source_service.get_data_source(
            db,
            data_source_id,
        )

        if data_source is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Data source not found.",
            )

        return data_source

    except SQLAlchemyError:
        logger.exception("Failed to retrieve data source")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve data source.",
        )


@router.put(
    "/{data_source_id}",
    response_model=DataSourceResponse,
)
def update_data_source(
    data_source_id: UUID,
    data_source_update: DataSourceUpdate,
    db: Session = Depends(get_db),
):
    try:
        db_data_source = data_source_service.get_data_source(
            db,
            data_source_id,
        )

        if db_data_source is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Data source not found.",
            )

        return data_source_service.update_data_source(
            db,
            db_data_source,
            data_source_update,
        )

    except HTTPException:
        raise

    except IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A data source with this name already exists.",
        )

    except SQLAlchemyError:
        logger.exception("Failed to update data source")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update data source.",
        )


@router.delete(
    "/{data_source_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_data_source(
    data_source_id: UUID,
    db: Session = Depends(get_db),
):
    try:
        db_data_source = data_source_service.get_data_source(
            db,
            data_source_id,
        )

        if db_data_source is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Data source not found.",
            )

        data_source_service.delete_data_source(
            db,
            db_data_source,
        )

    except HTTPException:
        raise

    except SQLAlchemyError:
        logger.exception("Failed to delete data source")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete data source.",
        )