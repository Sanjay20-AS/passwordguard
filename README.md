# PasswordGuard — Password Strength Analyzer & Security Suggestion Tool

PasswordGuard is a local-first cybersecurity application that evaluates password strength using a hybrid approach: custom Python heuristic analyzers combined with the offline `zxcvbn` library. It provides a transparent 0–100 score, model-based guesswork estimation, actionable security recommendations, passphrase guidance, and aggregate-only SQLite analysis history.

> **Security & Privacy Notice:** The React frontend sends the submitted password to the local FastAPI backend over localhost HTTP (`127.0.0.1:8000`) for in-memory analysis. No external password-analysis services are contacted, and plaintext passwords, password hashes, fingerprints, and personal information are never logged, stored in SQLite, or stored in browser storage.

---

## Features

- **Hybrid Offline Password Analysis:** Combines 8 custom Python analyzers with `zxcvbn` (`zxcvbn>=4.5.0`, MIT License).
- **Transparent 0–100 Scoring:** Deterministic point allocation across length, `zxcvbn` guessability, character diversity, and baseline, with explicit weakness penalties.
- **Model-Based Guesswork Estimation:** Converts `zxcvbn` `guesses_log10` into approximate guesswork bits (`guesses_log10 * log2(10)`).
- **Prioritized Security Recommendations:** Actionable, deduplicated advice (`high`, `medium`, `low`) plus general passphrase guidance.
- **Dark Cybersecurity Dashboard:** Responsive React + Vite UI with show/hide toggle, loading/error states, and automatic input clearing after analysis.
- **Aggregate-Only SQLite History:** Retains up to the **100 most recent** aggregate metadata records locally in `data/passwordguard.db`, with individual delete and two-step clear-all controls.

---

## Technology Stack

- **Frontend:** React 19, React DOM, Vite 6, CSS
- **Backend:** Python 3.11+, FastAPI, Uvicorn, Pydantic, `zxcvbn` (MIT)
- **Database:** SQLite (`sqlite3` standard library)
- **Testing:** `pytest` + `httpx` (backend), `vitest` + `@testing-library/react` + `jsdom` (frontend)

---

## Architecture Overview

See [docs/architecture.md](docs/architecture.md) for the system architecture diagram and [docs/workflow.md](docs/workflow.md) for the end-to-end application workflow.

1. **React + Vite Frontend (`http://localhost:5173`):** Validates that the configured `VITE_API_BASE_URL` targets only `http://127.0.0.1` or `http://localhost` before sending any request.
2. **FastAPI Backend (`http://127.0.0.1:8000`):** Bound to loopback (`127.0.0.1`) only, with CORS restricted to `http://localhost:5173` (`GET`, `POST`, `DELETE`). Enforces a 16 KiB (`16,384` bytes) incremental request-body limit on `POST /api/v1/analyze` and sanitizes all `422` and `500` error responses.
3. **SQLite (`data/passwordguard.db`):** Stores only the 12 approved aggregate columns in `analysis_history` using parameterized SQL and `BEGIN IMMEDIATE` transactions.

---

## Password Analysis & Scoring Methodology

### Custom Analyzers (`source: "custom"`)
- **Length (`length_analyzer.py`):** Unicode code-point length without normalization.
- **Character Diversity (`character_analyzer.py`):** Reports uppercase, lowercase, digits, symbols, whitespace, and unique-character counts. (Only the 4 core classes—uppercase, lowercase, digits, and symbols—count toward the diversity score.)
- **Repetition (`repetition_analyzer.py`):** Consecutive repeated characters (3+) and repeated multi-character sequences.
- **Sequences (`sequence_analyzer.py`):** Ascending/descending ASCII alphabetic and numeric sequences (3+).
- **Keyboard Patterns (`keyboard_analyzer.py`):** Deterministic QWERTY row and diagonal patterns (4+).
- **Common Passwords (`common_password_analyzer.py`):** Case-insensitive exact and trailing-digit/symbol variation matching against `data/common_passwords.txt` (curated educational list; no leaked dumps).
- **Dictionary Words (`dictionary_analyzer.py`):** CamelCase/alphabetic token matching (4+ chars) against `data/dictionary_words.txt` (curated educational list).
- **Personal Info (`personal_info_analyzer.py`):** Optional in-memory substring comparison against user-supplied context (disabled when omitted; never stored or returned; substring matching may produce false positives).

### Scoring Formula (0–100, Heuristic)
- **Length (max 30):** 0–7 chars: `0` | 8–11: `8` | 12–15: `16` | 16–19: `24` | 20+: `30`
- **Guessability via `zxcvbn` `guesses_log10` (max 50):** `<3`: `0` | `3..<5`: `10` | `5..<8`: `20` | `8..<10`: `30` | `10..<12`: `40` | `>=12`: `50`
- **Character Diversity (max 10):** Uses the 4 scoring classes (uppercase, lowercase, digits, symbols) — 0 classes: `0` | 1: `2` | 2: `5` | 3: `8` | 4: `10`. (Whitespace and unique-character counts are reported by the analyzer as informational statistics only.)
- **Baseline (max 10):** `10` for non-empty passwords; empty passwords always receive `0`.
- **Weakness Penalties:** Common password (`-30`), repetition (`-8`), sequence (`-8`), keyboard pattern (`-8`), dictionary word (`-8`), personal-information overlap (`-10`).
- **Clamping & Fallback:** Clamped to `0–100`. If `zxcvbn` is unavailable or invalid, guessability points are `0`, `scoring_limited` is `true`, and the score is capped at `59`.
- **Classification Bands:** `0–19: VERY WEAK` | `20–39: WEAK` | `40–59: MODERATE` | `60–79: STRONG` | `80–100: VERY STRONG`.

### Guessability Estimate
- Computed as `estimated_guesswork_bits = guesses_log10 * log2(10)`.
- This is a **model-based heuristic estimate of guesswork**, not guaranteed Shannon entropy, actual cracking time, or a guarantee against attacks.

---

## Privacy & SQLite History

- **Stored Columns (`analysis_history`):** `id`, `created_at` (UTC ISO timestamp), `score`, `classification`, `password_length`, `diversity_count`, `common_password_detected`, `repetition_detected`, `sequence_detected`, `keyboard_detected`, `dictionary_detected`, `scoring_limited`.
- **Never Stored:** Plaintext passwords, password hashes, fingerprints, personal information, raw request bodies, or `zxcvbn` tokens.
- **Retention Policy:** Atomically retains only the **100 most recent records** (`ORDER BY created_at DESC, id DESC`) on each insert.
- **Note:** The local SQLite file (`data/passwordguard.db`) is not encrypted at rest; risk is mitigated by storing only non-sensitive aggregate metadata.

---

## Prerequisites

- **Python:** 3.11+
- **Node.js:** 20+ and npm

---

## Setup & Startup

### 1. Backend (FastAPI)

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend (React + Vite)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Optionally copy `frontend/.env.example` to `frontend/.env` to configure `VITE_API_BASE_URL` (defaults to `http://127.0.0.1:8000`).

---

## API Endpoints

- `GET /api/v1/health` — Returns `{"application": "PasswordGuard", "status": "healthy"}`.
- `POST /api/v1/analyze` — Analyzes `{"password": "...", "personal_info": [...]}` in memory (max 256-char password, 16 KiB body limit) and returns sanitized scoring, findings, recommendations, passphrase guidance, and `history_saved`.
- `GET /api/v1/history?limit=100` — Lists recent aggregate history records newest first (`1 <= limit <= 100`).
- `DELETE /api/v1/history/{record_id}` — Deletes a single history record (`record_id >= 1`).
- `DELETE /api/v1/history` — Clears all history records without dropping the table.

---

## Running Tests & Production Build

- **Backend tests (`pytest`):**
  ```powershell
  cd backend
  .\.venv\Scripts\python.exe -m pytest -v
  ```
- **Frontend tests (`vitest`):**
  ```powershell
  cd frontend
  npm test
  ```
- **Frontend production build:**
  ```powershell
  cd frontend
  npm run build
  ```

---

## Project Directory Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── analyzers/          # Custom analyzers, zxcvbn wrapper, analysis_engine.py
│   │   ├── api/                # analyze.py, history.py
│   │   ├── core/               # config.py
│   │   ├── database/           # db.py, history_repository.py
│   │   ├── schemas/            # analyze.py, history.py
│   │   ├── services/           # scoring_service.py, recommendation_service.py
│   │   └── main.py
│   ├── tests/                  # pytest suite
│   ├── .env.example
│   └── requirements.txt
├── data/
│   ├── common_passwords.txt
│   └── dictionary_words.txt
├── docs/
├── frontend/
│   ├── src/
│   │   ├── services/           # analyzeApi.js, historyApi.js
│   │   ├── App.jsx
│   │   ├── App.test.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── .env.example
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## Screenshots

- *Placeholder: Main PasswordGuard Dashboard (Dark Cybersecurity Theme)*
- *Placeholder: Strength Overview, Guessability Estimate & Detailed Security Cards*
- *Placeholder: Password Analysis History & Clear-All Confirmation*

---

## Known Limitations & Future Improvements

- **Known Limitations:**
  - Scoring and guesswork estimates are heuristic and do not guarantee real-world password security.
  - Curated wordlists (`data/common_passwords.txt`, `data/dictionary_words.txt`) are intentionally compact, and the dictionary detector may miss lowercase concatenated words (e.g., `mysummer`). Keyboard pattern detection covers QWERTY layouts only.
  - Optional personal-information matching uses substring comparison, which can produce false positives.
  - Local SQLite history (`data/passwordguard.db`) is unencrypted at rest.
- **Future Improvements:**
  - Optional personal-information input fields in the React UI.
  - Expanded curated multi-layout keyboard and dictionary datasets.
