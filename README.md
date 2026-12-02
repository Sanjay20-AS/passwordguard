# PasswordGuard

PasswordGuard is a local-first cybersecurity project for password strength analysis and security recommendations.

> **Current Status:** Phase 1 — Project Foundation (minimal full-stack setup without password analysis or history features).

## Technology Stack

- **Frontend:** React, React DOM, Vite
- **Backend:** Python, FastAPI, Uvicorn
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
