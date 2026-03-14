# Database Schema (PostgreSQL)

## Core Tables

### `tenants`
- `id` (uuid, pk)
- `name` (text)
- `slug` (text, unique)
- `plan` (text: `free` | `pro`)
- `created_at` (timestamptz)

### `users`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk -> tenants.id)
- `email` (citext, unique)
- `password_hash` (text, nullable for oauth-only)
- `full_name` (text)
- `avatar_url` (text, nullable)
- `role` (text: `user` | `admin`)
- `oauth_provider` (text, nullable)
- `oauth_subject` (text, nullable)
- `is_active` (boolean)
- `created_at` (timestamptz)
- `updated_at` (timestamptz)

### `datasets`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `uploaded_by_user_id` (uuid, fk -> users.id)
- `name` (text)
- `description` (text, nullable)
- `source_filename` (text)
- `storage_key` (text, unique)
- `mime_type` (text)
- `file_size_bytes` (bigint)
- `status` (text: upload state machine)
- `row_count` (bigint, nullable)
- `column_count` (int, nullable)
- `schema_json` (jsonb)
- `profile_json` (jsonb)
- `created_at` (timestamptz)
- `updated_at` (timestamptz)

### `analysis_jobs`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `dataset_id` (uuid, fk -> datasets.id)
- `job_type` (text: `profile` | `insight` | `forecast`)
- `status` (text: `queued` | `running` | `completed` | `failed`)
- `attempts` (int)
- `error_message` (text, nullable)
- `started_at` (timestamptz, nullable)
- `finished_at` (timestamptz, nullable)
- `created_at` (timestamptz)

### `insights`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `dataset_id` (uuid, fk)
- `summary` (text)
- `key_insights` (jsonb)
- `warnings` (jsonb)
- `opportunities` (jsonb)
- `recommendations` (jsonb)
- `confidence_score` (numeric(5,2))
- `model_name` (text)
- `created_at` (timestamptz)

### `chart_specs`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `dataset_id` (uuid, fk)
- `chart_type` (text)
- `title` (text)
- `spec_json` (jsonb)
- `created_at` (timestamptz)

### `chat_sessions`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `dataset_id` (uuid, fk)
- `user_id` (uuid, fk -> users.id)
- `title` (text)
- `created_at` (timestamptz)
- `updated_at` (timestamptz)

### `chat_messages`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `session_id` (uuid, fk -> chat_sessions.id)
- `role` (text: `user` | `assistant`)
- `content` (text)
- `query_plan_json` (jsonb, nullable)
- `result_json` (jsonb, nullable)
- `created_at` (timestamptz)

### `usage_counters`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `metric` (text: `datasets_uploaded`, `chat_queries`, `analysis_runs`)
- `period_start` (date)
- `period_end` (date)
- `value` (bigint)
- unique (`tenant_id`, `metric`, `period_start`, `period_end`)

### `subscriptions`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk)
- `stripe_customer_id` (text, unique)
- `stripe_subscription_id` (text, unique, nullable)
- `plan` (text)
- `status` (text)
- `current_period_end` (timestamptz, nullable)
- `created_at` (timestamptz)
- `updated_at` (timestamptz)

### `audit_logs`
- `id` (uuid, pk)
- `tenant_id` (uuid, fk, nullable for global)
- `actor_user_id` (uuid, fk -> users.id, nullable)
- `event_type` (text)
- `event_payload` (jsonb)
- `created_at` (timestamptz)

## Indexing Strategy

- GIN indexes on frequently queried JSONB columns
- Composite index on (`tenant_id`, `created_at`) for major tables
- Index on `datasets.status` for job polling
- Index on `analysis_jobs.status` for workers
- Index on `chat_messages.session_id`
