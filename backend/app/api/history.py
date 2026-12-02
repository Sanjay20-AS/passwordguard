from fastapi import APIRouter, HTTPException, Path, Query, status

from app.database.history_repository import (
    clear_history_records,
    delete_history_record,
    list_history_records,
)
from app.schemas.history import (
    ClearHistoryResponse,
    DeleteHistoryResponse,
    HistoryListResponse,
)

router = APIRouter(prefix="/api/v1", tags=["history"])


@router.get("/history", response_model=HistoryListResponse)
def get_history(limit: int = Query(default=100, ge=1, le=100)) -> HistoryListResponse:
    """Return recent aggregate analysis history records newest first."""
    try:
        records = list_history_records(limit=limit)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to retrieve analysis history.",
        ) from None
    return HistoryListResponse(records=records)


@router.delete("/history/{record_id}", response_model=DeleteHistoryResponse)
def remove_history_record(
    record_id: int = Path(..., ge=1),
) -> DeleteHistoryResponse:
    """Delete a single aggregate history record by ID."""
    try:
        deleted = delete_history_record(record_id=record_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to delete history record.",
        ) from None
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="History record not found.",
        )
    return DeleteHistoryResponse(deleted=True, id=record_id)


@router.delete("/history", response_model=ClearHistoryResponse)
def clear_all_history() -> ClearHistoryResponse:
    """Clear all aggregate history records."""
    try:
        deleted_count = clear_history_records()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to clear analysis history.",
        ) from None
    return ClearHistoryResponse(cleared=True, deleted_count=deleted_count)
