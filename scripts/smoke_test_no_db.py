from pathlib import Path

import requests

BASE = "http://127.0.0.1:8000/api/v1"


def main() -> None:
    signup_payload = {
        "email": "smoke@example.com",
        "password": "strongpass123",
        "full_name": "Smoke User",
        "tenant_name": "Smoke Org",
    }
    signup = requests.post(f"{BASE}/auth/signup", json=signup_payload, timeout=30)
    signup.raise_for_status()
    token = signup.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    sample_path = Path("uploads") / "smoke_sales.csv"
    sample_path.parent.mkdir(parents=True, exist_ok=True)
    sample_path.write_text(
        "date,product,revenue\n"
        "2026-03-01,Alpha,100\n"
        "2026-03-02,Beta,160\n"
        "2026-03-03,Alpha,140\n"
        "2026-03-04,Beta,220\n"
        "2026-03-05,Alpha,180\n",
        encoding="utf-8",
    )

    with sample_path.open("rb") as fp:
        files = {"file": ("smoke_sales.csv", fp, "text/csv")}
        data = {"name": "Smoke Sales", "description": "No-DB local smoke dataset"}
        upload = requests.post(f"{BASE}/datasets/upload", files=files, data=data, headers=headers, timeout=60)
    upload.raise_for_status()
    dataset_id = upload.json()["dataset_id"]

    analyze = requests.post(f"{BASE}/datasets/{dataset_id}/analyze", headers=headers, timeout=120)
    analyze.raise_for_status()

    insights = requests.get(f"{BASE}/datasets/{dataset_id}/insights", headers=headers, timeout=60)
    insights.raise_for_status()

    charts = requests.get(f"{BASE}/datasets/{dataset_id}/charts", headers=headers, timeout=60)
    charts.raise_for_status()

    session = requests.post(
        f"{BASE}/datasets/{dataset_id}/chat/sessions",
        json={"title": "Smoke Session"},
        headers=headers,
        timeout=60,
    )
    session.raise_for_status()
    session_id = session.json()["session_id"]

    chat = requests.post(
        f"{BASE}/datasets/{dataset_id}/chat/sessions/{session_id}/messages",
        json={"content": "Which product has highest revenue?"},
        headers=headers,
        timeout=60,
    )
    chat.raise_for_status()

    print("OK")
    print("dataset_id:", dataset_id)
    print("insight_summary:", insights.json().get("summary", ""))
    print("charts_count:", len(charts.json()))
    print("chat_answer:", chat.json().get("answer", ""))


if __name__ == "__main__":
    main()
