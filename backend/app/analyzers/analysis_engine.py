from typing import Any, Optional

from app.analyzers.character_analyzer import analyze_characters
from app.analyzers.common_password_analyzer import analyze_common_password
from app.analyzers.dictionary_analyzer import analyze_dictionary
from app.analyzers.keyboard_analyzer import analyze_keyboard_patterns
from app.analyzers.length_analyzer import analyze_length
from app.analyzers.personal_info_analyzer import analyze_personal_info
from app.analyzers.repetition_analyzer import analyze_repetition
from app.analyzers.sequence_analyzer import analyze_sequences
from app.analyzers.zxcvbn_analyzer import analyze_with_zxcvbn


def analyze_password(
    password: str, personal_info: Optional[list[str]] = None
) -> dict[str, Any]:
    """Run all custom analyzers and supplementary zxcvbn analysis in memory."""
    length_result = analyze_length(password)
    character_result = analyze_characters(password)
    repetition_result = analyze_repetition(password)
    sequence_result = analyze_sequences(password)
    keyboard_result = analyze_keyboard_patterns(password)
    common_result = analyze_common_password(password)
    dictionary_result = analyze_dictionary(password)
    personal_result = analyze_personal_info(password, personal_info)
    zxcvbn_result = analyze_with_zxcvbn(password)

    findings = [
        length_result,
        character_result,
        repetition_result,
        sequence_result,
        keyboard_result,
        common_result,
        dictionary_result,
        personal_result,
        zxcvbn_result,
    ]

    return {
        "length": length_result,
        "character_diversity": character_result,
        "repetition": repetition_result,
        "sequence": sequence_result,
        "keyboard_pattern": keyboard_result,
        "common_password": common_result,
        "dictionary": dictionary_result,
        "personal_info": personal_result,
        "zxcvbn": zxcvbn_result,
        "findings": findings,
    }
