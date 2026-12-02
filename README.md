# PasswordGuard

PasswordGuard is a local-first cybersecurity project for password strength analysis and security recommendations.

> **Current Status:** Phase 2 — Python Password Analysis Engine (custom analyzers + offline `zxcvbn` integration; no API analysis endpoint, scoring, or history yet).

## Technology Stack

- **Frontend:** React, React DOM, Vite
- **Backend:** Python, FastAPI, Uvicorn, `zxcvbn` (MIT)
- **Database:** SQLite (`sqlite3` standard library)
- **Testing:** pytest, HTTPX

## Folder Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── analyzers/
│   │   ├── api/
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── database/
│   │   │   └── db.py
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   │   ├── test_db.py
│   │   └── test_health.py
│   ├── .env.example
│   └── requirements.txt
├── data/
├── docs/
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.11+
- Node.js 20+ and npm

## Backend Setup and Startup

1. Navigate to `backend/` and create a virtual environment:

   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. (Optional) Copy `backend/.env.example` to `backend/.env` if you need custom local settings.

4. Start the FastAPI server (bound to `127.0.0.1` only):

   ```powershell
   uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
   ```

## Health Endpoint

- `GET http://127.0.0.1:8000/api/v1/health`
- Response:
  ```json
  {
    "application": "PasswordGuard",
    "status": "healthy"
  }
  ```

## SQLite Initialization

SQLite is initialized automatically on backend startup via `init_db()` in `backend/app/database/db.py`. By default, it creates `data/passwordguard.db` (configurable via `DATABASE_PATH`). Database files are excluded from Git.

## Frontend Setup and Startup

1. Navigate to `frontend/` and install dependencies:

   ```powershell
   cd frontend
   npm install
   ```

2. (Optional) Copy `frontend/.env.example` to `frontend/.env` to customize `VITE_API_BASE_URL` (defaults to `http://127.0.0.1:8000`).

3. Start the Vite development server:

   ```powershell
   npm run dev
   ```

4. Open `http://localhost:5173` in your browser.

## Local Development Workflow

1. Start the backend server in one terminal (`uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`).
2. Start the frontend dev server in another terminal (`npm run dev`).
3. Run backend tests from `backend/`:
   ```powershell
   pytest
   ```
4. Build the frontend for production from `frontend/`:
   ```powershell
   npm run build
   ```

## Phase 2: Password Analysis Engine

PasswordGuard uses a hybrid offline analysis engine in `backend/app/analyzers/analysis_engine.py` combining custom Python analyzers with the `zxcvbn` library (`zxcvbn>=4.5.0`, MIT License):

- **Custom Analyzers (`source: "custom"`):**
  - `length_analyzer.py`: Unicode code-point length without normalization.
  - `character_analyzer.py`: Uppercase, lowercase, digit, symbol, whitespace, and unique-character counts.
  - `repetition_analyzer.py`: Repeated characters (3+) and repeated multi-character sequences.
  - `sequence_analyzer.py`: Ascending/descending alphabetic and numeric sequences.
  - `keyboard_analyzer.py`: Deterministic QWERTY keyboard patterns.
  - `common_password_analyzer.py`: Case-insensitive and predictable-variation matching against `data/common_passwords.txt`.
  - `dictionary_analyzer.py`: Whole-token (4+ chars) matching against `data/dictionary_words.txt`.
  - `personal_info_analyzer.py`: Optional in-memory comparison against user-provided context (disabled when omitted).
- **Supplementary Analyzer (`source: "zxcvbn"`):**
  - `zxcvbn_analyzer.py`: Offline `zxcvbn` evaluation returning sanitized `zxcvbn_score`, `guesses_log10`, and `pattern_types` without password fragments.

### Dataset Provenance & Licenses
- `data/common_passwords.txt` and `data/dictionary_words.txt` are project-authored, curated educational wordlists (MIT License). No leaked password dumps are used.

### Privacy & Limitations
- All analysis runs **100% offline in memory**; plaintext passwords, hashes, and personal info are never logged, stored, or returned in output.
- Results are **heuristic** and do not guarantee real-world password security. Curated wordlists are intentionally compact and may not catch every uncommon word or regional keyboard layout.

## Phase 3: Scoring, Guesswork Estimation & Recommendations

Implemented in `backend/app/services/scoring_service.py` and `backend/app/services/recommendation_service.py`:

### Scoring Formula (0–100, Heuristic)
- **Length (max 30):** 0–7 chars: `0`, 8–11: `8`, 12–15: `16`, 16–19: `24`, 20+: `30`.
- **Guessability via `zxcvbn` `guesses_log10` (max 50):** `<3`: `0`, `3..<5`: `10`, `5..<8`: `20`, `8..<10`: `30`, `10..<12`: `40`, `>=12`: `50`.
- **Character diversity (max 10):** 0 classes: `0`, 1: `2`, 2: `5`, 3: `8`, 4: `10`.
- **Baseline (max 10):** `10` for non-empty passwords; empty passwords always receive `0`.
- **Weakness penalties:** Common password (`-30`), repetition (`-8`), sequence (`-8`), keyboard pattern (`-8`), dictionary word (`-8`), personal-information overlap (`-10`).
- **Clamping & Fallback:** Clamped to `0–100`. If `zxcvbn` is unavailable or invalid, guessability points are `0`, `scoring_limited` is `true`, and the score is capped at `59`.

### Classification Bands
- `0–19`: `VERY WEAK`
- `20–39`: `WEAK`
- `40–59`: `MODERATE`
- `60–79`: `STRONG`
- `80–100`: `VERY STRONG`

### Guesswork Estimation
- Computed as `estimated_guesswork_bits = guesses_log10 * log2(10)`.
- This is a model-based heuristic estimate of guesswork, not guaranteed Shannon entropy, actual cracking time, or an official standard.

### Passphrase Guidance
- Use several unrelated words, aim for at least 16 characters, avoid famous quotes or personal details, use a unique passphrase per account, and store it in a reputable password manager.

## Phase 4: FastAPI Analysis Endpoint

### `POST /api/v1/analyze`

Analyzes a password in memory and returns sanitized scoring, guesswork estimation, detector findings, recommendations, and passphrase guidance.

#### Validation Rules
- `password`: required `string`, minimum length `1`, maximum length `256` (prevents resource abuse; never silently truncated).
- `personal_info`: optional list of `string` values (maximum `10` items).
- Validation errors (`422`) and internal errors (`500`) are sanitized and never echo submitted passwords or personal information.

#### Example Request (Synthetic)
```json
{
  "password": "SyntheticPassphrase!2026",
  "personal_info": ["SyntheticUser"]
}
```

#### Example Response Structure
```json
{
  "score": 82,
  "classification": "VERY STRONG",
  "scoring_limited": false,
  "score_components": {
    "length": 30,
    "guessability": 40,
    "character_diversity": 10,
    "baseline": 10
  },
  "penalties": {
    "common_password": 0,
    "repetition": 0,
    "sequence": 0,
    "keyboard_pattern": 0,
    "dictionary": -8,
    "personal_info": 0,
    "total": -8
  },
  "length": { "category": "length", "source": "custom", "detected": false, "length": 24, "is_empty": false, "is_short": false },
  "character_diversity": { "category": "character_diversity", "source": "custom", "detected": false, "diversity_count": 4 },
  "common_password": { "category": "common_password", "source": "custom", "detected": false },
  "repetition": { "category": "repetition", "source": "custom", "detected": false },
  "sequence": { "category": "sequence", "source": "custom", "detected": false },
  "keyboard_pattern": { "category": "keyboard_pattern", "source": "custom", "detected": false },
  "dictionary": { "category": "dictionary", "source": "custom", "detected": true, "word_matches": 1 },
  "personal_info": { "category": "personal_info", "source": "custom", "enabled": true, "detected": false, "match_count": 0 },
  "zxcvbn": { "category": "zxcvbn", "source": "zxcvbn", "available": true, "detected": false, "zxcvbn_score": 4 },
  "estimate": {
    "available": true,
    "guesses_log10": 10.5,
    "estimated_guesswork_bits": 34.88,
    "explanation": "This is a model-based estimate of guesswork derived from zxcvbn, not guaranteed Shannon entropy, actual cracking time, or a guarantee against attacks."
  },
  "recommendations": [
    {
      "priority": "medium",
      "category": "dictionary",
      "message": "Avoid relying on a single common word. Use several unrelated words or a longer unpredictable construction."
    }
  ],
  "passphrase_guidance": ["..."]
}
```

#### Privacy & Security Guarantees
- Passwords and personal information are processed in memory only and are never logged, persisted to SQLite, or returned in responses.
- Bound to `127.0.0.1:8000` with CORS restricted to `http://localhost:5173`.

## Phase 5: React Security Dashboard

### Features
- Dark cybersecurity dashboard in `frontend/src/App.jsx` and `frontend/src/index.css`.
- Accessible password input with show/hide toggle, empty-input validation, loading state, and automatic input clearing after analysis.
- Strength overview (0–100 score, classification badge, progress bar, and `scoring_limited` warning).
- Guessability estimate panel with model-based disclaimer.
- 8 security-analysis cards (length, character diversity, common password, repetition, sequential patterns, keyboard patterns, dictionary words, and personal-info overlap).
- Prioritized security recommendations and passphrase guidance.

### Frontend Tests & Build
- Run frontend tests:
  ```powershell
  cd frontend
  npm test
  ```
- Run production build:
  ```powershell
  cd frontend
  npm run build
  ```

## Phase 6: SQLite Aggregate Analysis History

### Stored Metadata (Strict Allowlist)
Stored locally in `data/passwordguard.db` (`analysis_history` table):
- `id`, `created_at` (UTC ISO timestamp), `score`, `classification`, `password_length`, `diversity_count`, `common_password_detected`, `repetition_detected`, `sequence_detected`, `keyboard_detected`, `dictionary_detected`, `scoring_limited`.
- **Never stored:** plaintext passwords, password hashes, fingerprints, personal information, raw request bodies, or `zxcvbn` tokens.

### Retention Policy
- Retains only the **100 most recent records** (`ORDER BY created_at DESC, id DESC`), pruned atomically in the same SQLite transaction as each insert.

### History Endpoints
- `GET /api/v1/history?limit=100`
- `DELETE /api/v1/history/{record_id}`
- `DELETE /api/v1/history`
