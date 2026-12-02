# PasswordGuard Application Workflow

This document explains how a user interacts with PasswordGuard, how password analysis and scoring run in memory, and how aggregate-only history is stored and managed in local SQLite.

## A. Application Workflow Diagram

```mermaid
flowchart TD
    Start(["1. User opens React + Vite Dashboard"]) --> LoadHist["13a. Frontend loads GET /api/v1/history"]
    Start --> Enter["2. User enters password locally"]
    Enter --> FrontVal{"3. Frontend non-empty check"}
    FrontVal -->|"Empty / whitespace"| ErrFront["Show validation error"]
    FrontVal -->|"Valid"| Send["4. POST http://127.0.0.1:8000/api/v1/analyze"]

    Send -->|"Network / CORS error"| ErrNet["Show backend unavailable error"]
    Send --> BodyLimit{"5. LimitAnalyzeBodyMiddleware (16 KiB) & Pydantic (1-256 chars)"}
    BodyLimit -->|"Oversized (413) or Invalid (422)"| ErrVal["Return sanitized 413/422 error"]
    BodyLimit -->|"Valid"| Analyze["6. analysis_engine.py: 8 custom analyzers + offline zxcvbn"]

    Analyze -->|"Unexpected error"| Err500["Return sanitized 500 error"]
    Analyze --> Score["7. scoring_service.py: 0-100 score, classification, guesswork bits"]
    Score --> Rec["8. recommendation_service.py: prioritized advice + passphrase guidance"]
    Rec --> Allowlist["9. Build allowlisted aggregate metadata (no password/PII/hashes)"]

    Allowlist --> SaveDB{"10. history_repository.py: BEGIN IMMEDIATE insert + 100-record prune"}
    SaveDB -->|"Success"| RespTrue["11a. Return AnalyzeResponse (history_saved: true)"]
    SaveDB -->|"DB failure"| RespFalse["11b. Return AnalyzeResponse (history_saved: false)"]

    RespTrue --> Display["12. Display score, cards, recommendations & clear password input"]
    RespFalse --> DisplayWarn["12b. Display results + non-blocking history_saved warning"]
    Display --> RefreshHist["13b. Refresh GET /api/v1/history"]

    RefreshHist --> HistActions{"14. User history actions"}
    HistActions -->|"Delete one"| DelOne["DELETE /api/v1/history/{record_id}"]
    HistActions -->|"Clear all (confirmed)"| DelAll["DELETE /api/v1/history"]
```

## B. Privacy Boundaries

- **In-memory processing:** Passwords are analyzed and scored strictly in memory on the local machine.
- **Localhost HTTP only:** The React frontend sends the password only to the local FastAPI backend (`http://127.0.0.1:8000`) and validates that `VITE_API_BASE_URL` is a loopback URL before calling `fetch`.
- **No password persistence:** Plaintext passwords, password hashes, fingerprints, and personal information are never logged, stored in SQLite, or stored in browser storage.
- **Allowlisted aggregate metadata:** SQLite (`data/passwordguard.db`) stores only the 12 approved aggregate columns (`id`, `created_at`, `score`, `classification`, `password_length`, `diversity_count`, and boolean weakness flags).
- **User-controlled deletion:** Users can delete individual history records or clear all history at any time.
- **Unencrypted at rest:** The local SQLite database file is not encrypted at rest; risk is mitigated by storing only non-sensitive aggregate metadata.

## C. Workflow Explanation

1. **Frontend Stage:** The user opens the dashboard, which fetches recent aggregate history. When the user submits a password, the frontend checks that it is non-empty, sends it to `POST /api/v1/analyze`, and clears the input field as soon as the response arrives.
2. **Backend Validation Stage:** `LimitAnalyzeBodyMiddleware` enforces a 16 KiB incremental body-size limit, and Pydantic (`AnalyzeRequest`) validates that `password` is a string between 1 and 256 characters.
3. **Analysis Stage:** `analysis_engine.py` runs 8 custom Python analyzers (length, character diversity, repetition, sequences, keyboard patterns, common passwords, dictionary words, and optional personal info) alongside offline `zxcvbn`.
4. **Scoring & Recommendation Stage:** `scoring_service.py` computes the 0–100 heuristic score, strength classification, and model-based guesswork bits, while `recommendation_service.py` generates prioritized, deduplicated advice.
5. **History Stage:** `analyze.py` passes only allowlisted aggregate fields to `history_repository.py`, which inserts the record and prunes older rows beyond 100 in a single `BEGIN IMMEDIATE` transaction. If saving fails, the analysis still succeeds with `history_saved: false`.

## D. Limitations

- Scoring and guesswork estimates are heuristic and do not guarantee real-world password security.
- Curated wordlists (`data/common_passwords.txt`, `data/dictionary_words.txt`) are compact, and the dictionary detector may miss lowercase concatenated words (e.g., `mysummer`).
- Keyboard pattern detection covers QWERTY layouts only.
- Optional personal-information matching uses substring comparison, which can produce false positives.
- Local SQLite history (`data/passwordguard.db`) is not encrypted at rest.
