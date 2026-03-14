# Deployment Architecture

## Environments

1. Development: local Docker Compose
2. Staging: cloud environment mirroring production limits
3. Production: managed services with autoscaling and monitoring

## Frontend Deployment (Vercel)

- Deploy `frontend` as Next.js application
- Environment variables:
  - `NEXT_PUBLIC_API_BASE_URL`
  - `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY`
  - `NEXT_PUBLIC_GOOGLE_CLIENT_ID`
- Enable preview deployments for PR validation

## Backend Deployment (Railway or AWS)

- Build container from `backend/Dockerfile`
- Run FastAPI with Uvicorn workers
- Attach managed Postgres and Redis
- Configure object storage credentials
- Set horizontal autoscaling based on CPU/RPS

## Worker Deployment

- Separate process image from backend source
- Consume queue from Redis
- Scale independently for long-running analysis jobs

## Required Managed Services

- PostgreSQL (primary relational store)
- Redis (queue and cache)
- S3-compatible object storage (datasets and exports)
- Optional: Sentry, OpenTelemetry collector

## DNS and Networking

- Frontend domain: `app.<your-domain>`
- Backend domain: `api.<your-domain>`
- Strict TLS and HSTS
- Backend ingress allows only expected methods and payload sizes

## CI/CD Outline

1. Lint + typecheck + tests
2. Build frontend and backend artifacts
3. Run migration check
4. Deploy staging
5. Smoke tests
6. Manual approval gate
7. Deploy production

## Environment Variables Governance

- `.env.example` is source-of-truth contract
- production secrets stored in provider secret manager
- rotate JWT, OAuth, Stripe, and AI keys periodically
