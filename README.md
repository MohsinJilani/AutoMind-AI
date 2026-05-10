# AutoMind AI

AutoMind AI is a combined car recommendation and customer support chatbot built around a FastAPI backend, a React frontend, SQLite logging, and an AI pipeline that keeps the existing scraping and ranking logic intact.

## What’s Included

- Car recommendation flow using intent detection, scraping, ranking, fallback recommendations, and explanation generation.
- Customer support FAQ flow with escalation for unresolved queries.
- Voice input/output in the React UI.
- SQLite interaction logging.
- Pytest coverage for unit, integration, database, case-independence, and concurrency checks.
- Optional analytics and native examples in R, C++, and Rust.

## Quick Start

1. Start everything with one command from the repo root:

```bash
python run_project.py
```

This starts the FastAPI backend in the background and the React frontend in the foreground.

2. Or run the backend directly if you only need the API:

```bash
cd backend
python run.py
```

3. Start the React frontend directly if needed:

```bash
cd frontend
npm install
npm run dev
```

4. Open the frontend and ask a car question or a support question.

## Docs

- [API documentation](docs/api.md)
- [Deployment guide](docs/deployment.md)
- [Validation summary](docs/validation.md)
