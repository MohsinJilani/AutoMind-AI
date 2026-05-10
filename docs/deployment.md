# Deployment Guide

## Backend

1. Install Python dependencies from `backend/requirements.txt`.
2. Set environment variables if needed:
   - `API_HOST`
   - `API_PORT`
   - `CHAT_DB_PATH`
   - `ENABLE_LIVE_SCRAPING`
3. Start the API:

```bash
cd backend
python run.py
```

For production, serve `api.app:app` with a process manager such as Uvicorn or Gunicorn + Uvicorn workers.

## Frontend

1. Install Node.js dependencies in `frontend/`.
2. Set `VITE_API_URL` to your deployed backend URL.
3. Run the React app locally with `npm run dev`.
4. Build for deployment with `npm run build`.

## Database

- SQLite is used for development and assignment testing.
- Replace the SQLite file with Postgres by swapping the storage implementation in `backend/database/db.py` if deploying to a managed platform.

## Optional Modules

- `backend/analytics/analytics.R` for offline analytics and reporting.
- `native/cpp/ranking_optimizer.cpp` for a C++ scoring example.
- `native/rust/src/main.rs` for a Rust gateway example.
