from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.analysis import ChartSpec, Insight
from app.models.dataset import Dataset
from app.services.analysis_service import run_analysis_pipeline
from data_engine.query.loader import load_dataframe_from_file
from data_engine.query.stats import simple_forecast

router = APIRouter()


@router.post("/{dataset_id}/analyze")
def analyze_dataset(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
        .first()
    )
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    local_file = Path("uploads") / dataset.storage_key.replace("/", "_")
    if not local_file.exists():
        raise HTTPException(status_code=400, detail="Dataset local file missing in dev mode")

    output = run_analysis_pipeline(db, dataset, str(local_file))
    return {"status": "completed", "output": output}


@router.get("/{dataset_id}/insights")
def insights(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    row = (
        db.query(Insight)
        .filter(Insight.dataset_id == dataset_id, Insight.tenant_id == current_user.tenant_id)
        .order_by(Insight.created_at.desc())
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Insights not found")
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
    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
        .first()
    )
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {"dataset_id": str(dataset.id), "status": dataset.status}


@router.get("/{dataset_id}/profile")
def profile(
    dataset_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
        .first()
    )
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return dataset.profile_json or {}


@router.get("/{dataset_id}/forecast")
def forecast(
    dataset_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    dataset = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
        .first()
    )
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    local_file = Path("uploads") / dataset.storage_key.replace("/", "_")
    if not local_file.exists():
        raise HTTPException(status_code=400, detail="Dataset local file missing in dev mode")
    df = load_dataframe_from_file(local_file)
    return simple_forecast(df)


@router.get("/{dataset_id}/charts")
def charts(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[dict]:
    rows = (
        db.query(ChartSpec)
        .filter(ChartSpec.dataset_id == dataset_id, ChartSpec.tenant_id == current_user.tenant_id)
        .order_by(ChartSpec.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(r.id),
            "chart_type": r.chart_type,
            "title": r.title,
            "spec": r.spec_json,
        }
        for r in rows
    ]
