from typing import Annotated, Any, Optional

from pydantic import BaseModel, Field, StrictStr, StringConstraints


class AnalyzeRequest(BaseModel):
    """Validated request payload for password analysis."""

    password: StrictStr = Field(..., min_length=1, max_length=256)
    personal_info: Optional[
        list[Annotated[StrictStr, StringConstraints(max_length=256)]]
    ] = Field(default=None, max_length=10)


class AnalyzeResponse(BaseModel):
    """Sanitized response payload for password analysis."""

    score: int
    classification: str
    scoring_limited: bool
    score_components: dict[str, int]
    penalties: dict[str, int]
    length: dict[str, Any]
    character_diversity: dict[str, Any]
    common_password: dict[str, Any]
    repetition: dict[str, Any]
    sequence: dict[str, Any]
    keyboard_pattern: dict[str, Any]
    dictionary: dict[str, Any]
    personal_info: dict[str, Any]
    zxcvbn: dict[str, Any]
    estimate: dict[str, Any]
    recommendations: list[dict[str, str]]
    passphrase_guidance: list[str]
    history_saved: bool = True
