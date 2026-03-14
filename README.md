# DataSense AI

DataSense AI is a full-stack SaaS AI Data Analyst Agent that ingests CSV/Excel business datasets and produces automated profiles, anomaly signals, trend forecasts, visual dashboards, and chat-based analysis.

## Implemented Stack

- Frontend: Next.js (App Router), TypeScript, TailwindCSS, Chart.js
- Backend: FastAPI, SQLAlchemy, JWT auth, OAuth-ready endpoints
- AI Layer: insight generation + chat explanation engine
- Data Engine: Pandas, NumPy, scikit-learn, DuckDB-ready architecture
- DB: PostgreSQL
- Queue/Cache: Redis + RQ worker
- Storage: S3-compatible design with local upload fallback for development
- Billing: Stripe checkout + webhook endpoint
- Deployment: Docker, Vercel (frontend), Railway/AWS (backend)

## Repository Structure

```text
frontend/
backend/
ai_engine/
data_engine/
auth/
billing/
infra/
docs/
```

## Core Features Implemented

1. Authentication
- Signup/login with JWT token issuance
- Password hashing using Argon2
- Current profile endpoint
- Google OAuth login and callback route scaffolding

2. Dataset Management
- Multipart upload for CSV/XLSX/XLS
- Metadata storage in PostgreSQL
- Dataset listing and details
- Preview endpoint

3. AI Data Analyst Pipeline
- Data profiling
- Correlation detection
- IsolationForest anomaly detection
- Trend summary and linear forecast
- Automated insight generation
- Chart spec generation

4. Chat With Data
- Safe question execution against dataframe (whitelisted planner)
- Query result explanation layer
- Chat sessions and messages persisted

5. Visualization + Export
- Chart specs persisted and served via API
- Insight export endpoint
- Chart export endpoint

6. Billing + Admin
- Stripe checkout session endpoint
- Stripe webhook verifier endpoint
- Admin metrics endpoints (users, datasets, usage)

7. Security and SaaS Controls
- Tenant isolation in schema and queries
- Input validation with Pydantic
- In-memory API rate limiting middleware
- Strict file type checks for upload

## Local Development

### 1. Configure environment

Copy root `.env.example` to `.env` and set values.

### 2. Run services with Docker Compose

```bash
docker compose up --build
```

Services:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API docs: http://localhost:8000/docs
- MinIO console: http://localhost:9001

### 3. Run manually (optional)

Backend:
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:
```bash
cd frontend
npm install
npm run dev
```

## Deployment

### Frontend (Vercel)
- Root directory: `frontend`
- Build command: `npm run build`
- Required env vars:
	- `NEXT_PUBLIC_API_BASE_URL`
	- `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY`
	- `NEXT_PUBLIC_GOOGLE_CLIENT_ID`

### Backend (Railway or AWS)
- Build context: repository root
- Dockerfile: `backend/Dockerfile`
- Run command: default in Dockerfile (Uvicorn)
- Required env vars: see root `.env.example`

### Worker
- Dockerfile: `infra/docker/backend.worker.Dockerfile`
- Run as separate process attached to same Redis/Postgres

## API Endpoints (high-level)

- Auth: `/api/v1/auth/*`
- Datasets: `/api/v1/datasets/*`
- Analysis: `/api/v1/datasets/{dataset_id}/analyze|insights|charts|forecast`
- Chat: `/api/v1/datasets/{dataset_id}/chat/sessions/*`
- Billing: `/api/v1/billing/*`
- Admin: `/api/v1/admin/*`

## Important Notes

- Current OAuth callback is scaffolded and secured with state check; production token exchange is next hardening task.
- Safe query planner intentionally supports a constrained subset of question patterns for secure execution.
- For production, replace local file persistence with signed S3 upload/download and background queue orchestration per tenant.
