# PasswordGuard System Architecture

PasswordGuard is a local-first full-stack cybersecurity application. The React + Vite frontend communicates with the FastAPI backend over localhost HTTP (`127.0.0.1:8000`), while all password analysis and scoring run strictly in memory and only allowlisted aggregate metadata is persisted to SQLite.

## Architecture Diagram

```mermaid
flowchart LR
    subgraph Client["Frontend (http://localhost:5173)"]
        UI["React + Vite Dashboard (App.jsx)"]
        API_A["analyzeApi.js (Loopback URL Guard)"]
        API_H["historyApi.js (Loopback URL Guard)"]
        UI --> API_A
        UI --> API_H
    end

    subgraph Backend["FastAPI Backend (127.0.0.1:8000, CORS: localhost:5173)"]
        MW["LimitAnalyzeBodyMiddleware (16 KiB Limit) & Sanitized 422/500"]
        EP_A["POST /api/v1/analyze"]

        subgraph HistoryAPI["History Endpoints"]
            EP_H_GET["GET /api/v1/history"]
            EP_H_DEL1["DELETE /api/v1/history/{record_id}"]
            EP_H_DELA["DELETE /api/v1/history"]
        end

        subgraph MemoryOnly["In-Memory Analysis & Scoring (No Persistence)"]
            ENG["analysis_engine.py (analyze_password)"]
            CUSTOM["8 Custom Analyzers"]
            ZX["zxcvbn_analyzer.py (Offline zxcvbn)"]
            SCORE["scoring_service.py (calculate_score)"]
            REC["recommendation_service.py (generate_recommendations)"]

            ENG <-->|"Password in memory / Findings"| CUSTOM
            ENG <-->|"Password in memory / Sanitized metrics"| ZX
            SCORE <-->|"Findings / Recommendations + Guidance"| REC
        end

        subgraph Persistence["Aggregate-Only Persistence"]
            REPO["history_repository.py (BEGIN IMMEDIATE, 100-Record Cap)"]
        end

        MW --> EP_A
        EP_A -->|"1. Password in memory"| ENG
        ENG -->|"2. Structured analysis"| SCORE
        SCORE -->|"3. Score, estimate, recommendations"| EP_A
        EP_A -->|"4. Allowlisted aggregate fields only"| REPO

        EP_H_GET <--> REPO
        EP_H_DEL1 <--> REPO
        EP_H_DELA <--> REPO
    end

    DB[("Local SQLite (data/passwordguard.db)\nanalysis_history (12 columns)\nNo passwords, hashes, or PII")]

    API_A -->|"POST /api/v1/analyze (localhost HTTP)"| MW
    EP_A -->|"AnalyzeResponse + history_saved"| UI
    API_H <-->|"localhost HTTP"| HistoryAPI
    REPO <-->|"Parameterized SQL"| DB
```

## Layer Overview

- **Frontend (`frontend/src/`):** `App.jsx` renders the dark cybersecurity dashboard and clears the password input after analysis. `analyzeApi.js` and `historyApi.js` validate that `VITE_API_BASE_URL` targets only `http://127.0.0.1` or `http://localhost` before calling `fetch`.
- **API & Security Middleware (`backend/app/main.py`, `api/`):** Bound to `127.0.0.1:8000` with CORS restricted to `http://localhost:5173`. `LimitAnalyzeBodyMiddleware` enforces a 16 KiB incremental body-size limit on `POST /api/v1/analyze`, and custom handlers sanitize `422` and `500` responses.
- **In-Memory Analysis & Scoring (`analyzers/`, `services/`):** `analysis_engine.py` coordinates 8 custom Python analyzers and offline `zxcvbn`. `scoring_service.py` computes the 0–100 score, classification, and guesswork bits, and `recommendation_service.py` generates prioritized advice.
- **Aggregate History (`database/`):** `history_repository.py` stores only the 12 approved aggregate columns in `data/passwordguard.db` using parameterized SQL and `BEGIN IMMEDIATE` transactions, pruning older rows beyond the 100 most recent records.

## Data Flows & Privacy Boundaries

1. **Password Analysis Flow:** The frontend sends `{"password": "..."}` over localhost HTTP to `POST /api/v1/analyze`. The password is validated (1–256 chars), analyzed and scored **strictly in memory**, and never written to logs or SQLite. Only allowlisted aggregate metadata (score, classification, length, diversity count, boolean flags) is passed to `history_repository.py`.
2. **History Flow:** `GET /api/v1/history`, `DELETE /api/v1/history/{record_id}`, and `DELETE /api/v1/history` read or remove aggregate metadata records from `analysis_history`. Plaintext passwords, password hashes, fingerprints, and personal information are never stored or returned.
