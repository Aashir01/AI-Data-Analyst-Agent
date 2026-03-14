# Security Architecture

## Security Principles

1. Tenant data isolation by design
2. Deny-by-default authorization
3. Minimal privileges for services and tokens
4. Strict input validation and output encoding
5. Defense-in-depth across API, storage, and execution layers

## Authentication and Session Security

- Passwords hashed using Argon2id
- JWT access tokens are short-lived
- Refresh token rotation with revocation support
- OAuth login via Google with verified state parameter
- Device/session management records for account security

## API Protection

- Pydantic request validation on all endpoints
- Rate limiting on auth, upload, and chat endpoints
- CORS restricted to known frontend domains
- Centralized exception handling without sensitive leakage
- API keys and secrets only via environment variables / secret manager

## File Upload Security

- MIME and extension validation with server-side checks
- Max file size per plan tier
- Virus scanning hook (ClamAV or provider-native)
- Store raw files in private bucket only
- Access through short-lived signed URLs

## Safe Query Execution for Chat

- No unrestricted `exec` or arbitrary Python evaluation
- Translate NL queries to approved intermediate plan
- Execute with restricted adapter over DuckDB/Pandas
- Enforce statement timeout, row cap, and memory quota
- Block unsafe keywords and unsupported operations

## Data Protection

- TLS in transit
- Encryption at rest for Postgres and object storage
- Secrets in managed secret stores for production
- Audit logs for admin actions and billing changes
- PII minimization and optional masking in exports

## Monitoring and Incident Readiness

- Structured logs with trace IDs
- Security-relevant event stream (auth failures, limit hits, denied actions)
- Alerting for suspicious patterns and error spikes
- Backup + restore runbooks for Postgres and storage
