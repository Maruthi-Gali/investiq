from datetime import date
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.models import Document
from backend.app.schemas import (
    DocumentProcessingResponse,
    DocumentResponse,
    DocumentSearchRequest,
    DocumentSearchResponse,
)
from backend.app.services.document_ingestion import (
    DuplicateDocumentError,
    DocumentIngestionError,
    ingest_document,
)

from backend.app.services.document_retrieval import (
    DocumentRetrievalError,
    search_documents,
)

router = APIRouter(
    prefix="/api/v1/documents",
    tags=["Documents"],
)


@router.post(
    "/upload",
    response_model=DocumentProcessingResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    request: Request,
    company_id: UUID = Form(...),
    title: str = Form(...),
    document_type: str = Form(...),
    file: UploadFile = File(...),
    data_source_id: UUID | None = Form(default=None),
    reporting_period: str | None = Form(default=None),
    reporting_date: date | None = Form(default=None),
    source_url: str | None = Form(default=None),
    db: Session = Depends(get_db),
):
    try:
        document = await ingest_document(
            db=db,
            company_id=company_id,
            title=title,
            document_type=document_type,
            file=file,
            embedding_provider=request.app.state.embedding_provider,
            vector_store=request.app.state.vector_store,
            data_source_id=data_source_id,
            reporting_period=reporting_period,
            reporting_date=reporting_date,
            source_url=source_url,
        )

        return DocumentProcessingResponse(
            document_id=document.id,
            processing_status=document.processing_status,
            total_chunks=document.total_chunks,
            message="Document uploaded and processed successfully.",
        )

    except DuplicateDocumentError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        error_message = str(exc)

        if error_message == "Company not found.":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=error_message,
            ) from exc

        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=error_message,
        ) from exc

    except DocumentIngestionError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc


@router.post(
    "/search",
    response_model=DocumentSearchResponse,
)
def search_uploaded_documents(
    payload: DocumentSearchRequest,
    request: Request,
):
    try:
        # Retrieve relevant document chunks.
        results = search_documents(
            query=payload.query,
            embedding_provider=request.app.state.embedding_provider,
            vector_store=request.app.state.vector_store,
            limit=payload.limit,
        )

        return DocumentSearchResponse(
            query=payload.query,
            total_results=len(results),
            results=results,
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc

    except DocumentRetrievalError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc


@router.get(
    "/{document_id}",
    response_model=DocumentResponse,
)
def get_document(
    document_id: UUID,
    db: Session = Depends(get_db),
):
    document = db.get(Document, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found.",
        )

    return document