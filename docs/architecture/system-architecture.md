# System Architecture

## Overview

DataSense AI is designed as a modular, multi-tenant SaaS with separated concerns:

1. `frontend` (Next.js): user interface and authenticated client workflows
2. `backend` (FastAPI): API gateway, auth, orchestration, persistence
3. `data_engine` (Python modules): deterministic dataset operations and analytics
4. `ai_engine` (Python modules): LLM orchestration for insights and chat narratives
5. `infra` (Docker and cloud deployment assets): runtime dependencies and deployment definitions

## High-Level Component Graph

```text
[Browser / Next.js Frontend]
          |
          v
[FastAPI API Layer] ---> [PostgreSQL]
          |                 |
          |                 v
          |             [Usage, metadata,
          |              insights, billing]
          |
          +--> [Redis Queue/Cache] <--> [Worker Processes]
          |                               |
          |                               +--> [data_engine]
          |                               +--> [ai_engine]
          |
          +--> [Object Storage (S3/Supabase)]

[Stripe] --------> [Billing Webhooks API]
[Google OAuth] --> [Auth API]
```

## Service Boundaries

### Frontend (`frontend`)
- Render dashboard, datasets, charts, chat, billing, settings, admin
- Handle OAuth login redirects and client session state
- Consume backend APIs only; no direct DB or storage access

### Backend (`backend`)
- AuthN/AuthZ and tenant isolation
- File upload signing and ingestion orchestration
- API endpoints for dataset metadata, insights, charts, chat, billing
- Queue analysis jobs and persist outputs

### Data Engine (`data_engine`)
- File parsing (CSV/XLSX)
- Schema inference and data cleaning
- Statistical profiling and anomaly detection
- Correlation and trend extraction
- Safe query execution for chat analysis plans

### AI Engine (`ai_engine`)
- Prompt building from structured analytics outputs
- Insight generation and recommendation synthesis
- Forecast interpretation and plain-English narratives
- Chat response generation from query outputs

## Multi-Tenant Data Isolation

Isolation strategy:

- Every table includes `tenant_id` and `user_id` as required
- Backend always resolves current tenant from JWT claims
- Query layer applies tenant scoping in all data access repositories
- Object storage paths namespaced by `tenant_id/dataset_id/*`
- Signed URLs are short-lived and tenant-scoped

## Core Runtime Patterns

1. API-first architecture with versioning (`/api/v1`)
2. Async analysis pipeline via queue worker
3. Deterministic analytics in `data_engine`; generative narratives in `ai_engine`
4. Background tasks for expensive operations (profiling, forecasting, chart artifacts)
5. Idempotent job processing with status transitions and retries

## Non-Functional Targets

- Horizontal scaling: stateless API + worker replicas
- Security: strict input validation, least privilege, signed storage access
- Reliability: retry semantics, dead-letter handling, and structured logs
- Observability: request IDs, traces, metrics, error aggregation
