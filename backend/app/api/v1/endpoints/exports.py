from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.analysis import ChartSpec, Insight

router = APIRouter()


@router.get("/{dataset_id}/exports/insights")
def export_insights(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    row = (
        db.query(Insight)
        .filter(Insight.dataset_id == dataset_id, Insight.tenant_id == current_user.tenant_id)
        .order_by(Insight.created_at.desc())
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Insights not found")
    return {
        "dataset_id": str(dataset_id),
        "summary": row.summary,
        "key_insights": row.key_insights,
        "warnings": row.warnings,
        "opportunities": row.opportunities,
        "recommendations": row.recommendations,
    }


@router.get("/{dataset_id}/exports/charts/{chart_id}")
def export_chart(
    dataset_id: UUID,
    chart_id: UUID,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    row = (
        db.query(ChartSpec)
        .filter(
            ChartSpec.id == chart_id,
            ChartSpec.dataset_id == dataset_id,
            ChartSpec.tenant_id == current_user.tenant_id,
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Chart not found")
    return {"id": str(row.id), "chart_type": row.chart_type, "title": row.title, "spec": row.spec_json}
