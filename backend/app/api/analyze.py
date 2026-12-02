from fastapi import APIRouter, HTTPException, status

from app.analyzers.analysis_engine import analyze_password
from app.schemas.analyze import AnalyzeRequest, AnalyzeResponse
from app.services.scoring_service import calculate_score

router = APIRouter(prefix="/api/v1", tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_password_endpoint(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Analyze a password in memory and return sanitized scoring and recommendations."""
    try:
        analysis = analyze_password(
            payload.password, personal_info=payload.personal_info
        )
        scored = calculate_score(analysis)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Password analysis failed due to an internal error.",
        ) from None

    return AnalyzeResponse(
        score=scored["score"],
        classification=scored["classification"],
        scoring_limited=scored["scoring_limited"],
        score_components=scored["score_components"],
        penalties=scored["penalties"],
        length=analysis["length"],
        character_diversity=analysis["character_diversity"],
        common_password=analysis["common_password"],
        repetition=analysis["repetition"],
        sequence=analysis["sequence"],
        keyboard_pattern=analysis["keyboard_pattern"],
        dictionary=analysis["dictionary"],
        personal_info=analysis["personal_info"],
        zxcvbn=analysis["zxcvbn"],
        estimate=scored["estimate"],
        recommendations=scored["recommendations"],
        passphrase_guidance=scored["passphrase_guidance"],
    )
