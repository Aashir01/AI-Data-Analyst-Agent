# API Contract (v1)

Base path: `/api/v1`

## Auth
- `POST /auth/signup`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /auth/logout`
- `GET /auth/google/login`
- `GET /auth/google/callback`
- `GET /auth/me`

## Datasets
- `POST /datasets/upload-url` (returns signed URL)
- `POST /datasets/confirm-upload`
- `GET /datasets`
- `GET /datasets/{dataset_id}`
- `GET /datasets/{dataset_id}/preview`
- `DELETE /datasets/{dataset_id}`

## Analysis
- `POST /datasets/{dataset_id}/analyze`
- `GET /datasets/{dataset_id}/analysis-status`
- `GET /datasets/{dataset_id}/profile`
- `GET /datasets/{dataset_id}/insights`
- `GET /datasets/{dataset_id}/charts`
- `GET /datasets/{dataset_id}/forecast`

## Chat
- `POST /datasets/{dataset_id}/chat/sessions`
- `GET /datasets/{dataset_id}/chat/sessions`
- `GET /datasets/{dataset_id}/chat/sessions/{session_id}`
- `POST /datasets/{dataset_id}/chat/sessions/{session_id}/messages`

## Export
- `GET /datasets/{dataset_id}/exports/insights`
- `GET /datasets/{dataset_id}/exports/charts/{chart_id}`

## Billing
- `POST /billing/checkout-session`
- `GET /billing/subscription`
- `POST /billing/webhooks/stripe`

## Admin
- `GET /admin/users`
- `GET /admin/datasets`
- `GET /admin/usage`
- `GET /admin/health`

## Common Response Envelope

```json
{
  "success": true,
  "data": {},
  "error": null,
  "request_id": "uuid"
}
```

## Error Format

```json
{
  "success": false,
  "data": null,
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "Daily chat quota reached for your plan"
  },
  "request_id": "uuid"
}
```
