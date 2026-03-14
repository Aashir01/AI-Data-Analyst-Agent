from datetime import datetime
from types import SimpleNamespace
from uuid import uuid4

DEV_DATASETS: dict[str, dict] = {}
DEV_INSIGHTS: dict[str, dict] = {}
DEV_CHARTS: dict[str, list[dict]] = {}
DEV_CHAT_SESSIONS: dict[str, dict] = {}
DEV_CHAT_MESSAGES: dict[str, list[dict]] = {}


def create_dataset(
    tenant_id: str,
    user_id: str,
    name: str,
    description: str | None,
    source_filename: str,
    storage_key: str,
    mime_type: str,
    file_size_bytes: int,
) -> dict:
    dataset_id = str(uuid4())
    row = {
        "id": dataset_id,
        "tenant_id": str(tenant_id),
        "uploaded_by_user_id": str(user_id),
        "name": name,
        "description": description,
        "source_filename": source_filename,
        "storage_key": storage_key,
        "mime_type": mime_type,
        "file_size_bytes": file_size_bytes,
        "status": "uploaded",
        "row_count": None,
        "column_count": None,
        "schema_json": None,
        "profile_json": None,
        "created_at": datetime.utcnow(),
    }
    DEV_DATASETS[dataset_id] = row
    return row


def list_datasets(tenant_id: str) -> list[dict]:
    return [d for d in DEV_DATASETS.values() if d["tenant_id"] == str(tenant_id)]


def get_dataset(dataset_id: str, tenant_id: str) -> dict | None:
    row = DEV_DATASETS.get(str(dataset_id))
    if not row:
        return None
    if row["tenant_id"] != str(tenant_id):
        return None
    return row


def update_dataset(dataset_id: str, **updates) -> None:
    if dataset_id in DEV_DATASETS:
        DEV_DATASETS[dataset_id].update(updates)


def save_analysis(dataset_id: str, insight: dict, charts: list[dict], profile: dict) -> None:
    DEV_INSIGHTS[dataset_id] = insight
    DEV_CHARTS[dataset_id] = charts
    update_dataset(
        dataset_id,
        status="completed",
        row_count=profile.get("rows"),
        column_count=profile.get("columns"),
        schema_json=profile.get("schema"),
        profile_json=profile,
    )


def get_insight(dataset_id: str) -> dict | None:
    return DEV_INSIGHTS.get(str(dataset_id))


def get_charts(dataset_id: str) -> list[dict]:
    return DEV_CHARTS.get(str(dataset_id), [])


def create_chat_session(dataset_id: str, tenant_id: str, user_id: str, title: str) -> dict:
    session_id = str(uuid4())
    row = {
        "id": session_id,
        "dataset_id": str(dataset_id),
        "tenant_id": str(tenant_id),
        "user_id": str(user_id),
        "title": title,
        "updated_at": datetime.utcnow(),
    }
    DEV_CHAT_SESSIONS[session_id] = row
    DEV_CHAT_MESSAGES[session_id] = []
    return row


def list_chat_sessions(dataset_id: str, tenant_id: str) -> list[dict]:
    return [
        s
        for s in DEV_CHAT_SESSIONS.values()
        if s["dataset_id"] == str(dataset_id) and s["tenant_id"] == str(tenant_id)
    ]


def get_chat_session(session_id: str, dataset_id: str, tenant_id: str) -> dict | None:
    session = DEV_CHAT_SESSIONS.get(str(session_id))
    if not session:
        return None
    if session["dataset_id"] != str(dataset_id) or session["tenant_id"] != str(tenant_id):
        return None
    return session


def append_chat_message(session_id: str, role: str, content: str, result: dict | None = None) -> dict:
    msg = {
        "id": str(uuid4()),
        "role": role,
        "content": content,
        "result": result,
        "created_at": datetime.utcnow(),
    }
    DEV_CHAT_MESSAGES.setdefault(str(session_id), []).append(msg)
    if session_id in DEV_CHAT_SESSIONS:
        DEV_CHAT_SESSIONS[session_id]["updated_at"] = datetime.utcnow()
    return msg


def get_chat_messages(session_id: str) -> list[dict]:
    return DEV_CHAT_MESSAGES.get(str(session_id), [])


def admin_stats(tenant_id: str) -> dict:
    datasets = list_datasets(tenant_id)
    completed = [d for d in datasets if d.get("status") == "completed"]
    jobs = len(completed)
    return {
        "users": [
            {
                "id": "dev-user",
                "email": "dev@datasense.local",
                "role": "admin",
                "active": True,
            }
        ],
        "datasets_total": len(datasets),
        "datasets_completed": len(completed),
        "analysis_jobs": jobs,
    }


def as_namespace(row: dict) -> SimpleNamespace:
    return SimpleNamespace(**row)
