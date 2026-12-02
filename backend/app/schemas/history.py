from pydantic import BaseModel


class HistoryRecord(BaseModel):
    """Sanitized aggregate password-analysis history record."""

    id: int
    created_at: str
    score: int
    classification: str
    password_length: int
    diversity_count: int
    common_password_detected: bool
    repetition_detected: bool
    sequence_detected: bool
    keyboard_detected: bool
    dictionary_detected: bool
    scoring_limited: bool


class HistoryListResponse(BaseModel):
    """Response payload for listing aggregate history records."""

    records: list[HistoryRecord]


class DeleteHistoryResponse(BaseModel):
    """Response payload for deleting a single history record."""

    deleted: bool
    id: int


class ClearHistoryResponse(BaseModel):
    """Response payload for clearing all history records."""

    cleared: bool
    deleted_count: int
