from pathlib import Path
import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.analysis import ChartSpec, Insight
from app.models.dataset import Dataset
from app.services import dev_store
from app.services.analysis_service import run_analysis_pipeline, run_analysis_pipeline_local
from data_engine.query.loader import load_dataframe_from_file
from data_engine.query.stats import simple_forecast

router = APIRouter()


@router.post("/{dataset_id}/analyze")
def analyze_dataset(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    try:
        dataset = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        dataset = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    storage_key = dataset.storage_key if hasattr(dataset, "storage_key") else dataset.get("storage_key")
    local_file = Path("uploads") / storage_key.replace("/", "_")
    if not local_file.exists():
        raise HTTPException(status_code=400, detail="Dataset local file missing in dev mode")

    if hasattr(dataset, "id"):
        output = run_analysis_pipeline(db, dataset, str(local_file))
    else:
        output = run_analysis_pipeline_local(str(local_file))
        dev_store.save_analysis(str(dataset_id), output["insight"], output["charts"], output["profile"])
    return {"status": "completed", "output": output}


@router.get("/{dataset_id}/insights")
def insights(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    try:
        row = (
            db.query(Insight)
            .filter(Insight.dataset_id == dataset_id, Insight.tenant_id == current_user.tenant_id)
            .order_by(Insight.created_at.desc())
            .first()
        )
    except SQLAlchemyError:
        row = dev_store.get_insight(str(dataset_id))
    if not row:
        raise HTTPException(status_code=404, detail="Insights not found")
    if isinstance(row, dict):
        return row
    return {
        "summary": row.summary,
        "key_insights": row.key_insights,
        "warnings": row.warnings,
        "opportunities": row.opportunities,
        "recommendations": row.recommendations,
        "confidence_score": float(row.confidence_score),
    }


@router.get("/{dataset_id}/analysis-status")
def analysis_status(
    dataset_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        dataset = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        dataset = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    if isinstance(dataset, dict):
        return {"dataset_id": str(dataset.get("id")), "status": dataset.get("status")}
    return {"dataset_id": str(dataset.id), "status": dataset.status}


@router.get("/{dataset_id}/profile")
def profile(
    dataset_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        dataset = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        dataset = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    if isinstance(dataset, dict):
        return dataset.get("profile_json") or {}
    return dataset.profile_json or {}


@router.get("/{dataset_id}/forecast")
def forecast(
    dataset_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        dataset = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        dataset = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    storage_key = dataset.storage_key if hasattr(dataset, "storage_key") else dataset.get("storage_key")
    local_file = Path("uploads") / storage_key.replace("/", "_")
    if not local_file.exists():
        raise HTTPException(status_code=400, detail="Dataset local file missing in dev mode")
    df = load_dataframe_from_file(local_file)
    return simple_forecast(df)


@router.get("/{dataset_id}/charts")
def charts(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[dict]:
    try:
        rows = (
            db.query(ChartSpec)
            .filter(ChartSpec.dataset_id == dataset_id, ChartSpec.tenant_id == current_user.tenant_id)
            .order_by(ChartSpec.created_at.desc())
            .all()
        )
    except SQLAlchemyError:
        rows = dev_store.get_charts(str(dataset_id))
        return [
            {
                "id": str(idx),
                "chart_type": r.get("chart_type"),
                "title": r.get("title"),
                "spec": r.get("spec"),
                "category": r.get("category"),
                "priority": r.get("priority"),
            }
            for idx, r in enumerate(rows)
        ]
    payload: list[dict] = []
    seen: set[str] = set()
    for r in rows:
        spec_json = r.spec_json or {}
        if isinstance(spec_json, dict) and "spec" in spec_json:
            spec = spec_json.get("spec")
            category = spec_json.get("category")
            priority = spec_json.get("priority")
        else:
            # Backward compatibility for older chart rows that stored only raw chart config.
            spec = spec_json
            category = None
            priority = None

        dedupe_key = json.dumps(
            {
                "chart_type": r.chart_type,
                "title": r.title,
                "spec": spec,
            },
            sort_keys=True,
            default=str,
        )
        if dedupe_key in seen:
            continue
        seen.add(dedupe_key)

        payload.append(
            {
                "id": str(r.id),
                "chart_type": r.chart_type,
                "title": r.title,
                "spec": spec,
                "category": category,
                "priority": priority,
            }
        )
    return payload
