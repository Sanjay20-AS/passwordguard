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
