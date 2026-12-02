from fastapi import APIRouter, HTTPException, status

from app.analyzers.analysis_engine import analyze_password
from app.database.history_repository import insert_history_record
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

    history_saved = True
    try:
        insert_history_record(
            {
                "score": scored["score"],
                "classification": scored["classification"],
                "password_length": analysis["length"]["length"],
                "diversity_count": analysis["character_diversity"]["diversity_count"],
                "common_password_detected": analysis["common_password"]["detected"],
                "repetition_detected": analysis["repetition"]["detected"],
                "sequence_detected": analysis["sequence"]["detected"],
                "keyboard_detected": analysis["keyboard_pattern"]["detected"],
                "dictionary_detected": analysis["dictionary"]["detected"],
                "scoring_limited": scored["scoring_limited"],
            }
        )
    except Exception:
        history_saved = False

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
        history_saved=history_saved,
    )
