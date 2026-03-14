from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.analysis import AnalysisJob
from app.models.dataset import Dataset
from app.models.user import User
from app.services import dev_store

router = APIRouter()


def _ensure_admin(user: User) -> None:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")


@router.get("/users")
def users(db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[dict]:
    _ensure_admin(current_user)
    try:
        rows = db.query(User).filter(User.tenant_id == current_user.tenant_id).all()
        return [{"id": str(u.id), "email": u.email, "role": u.role, "active": u.is_active} for u in rows]
    except SQLAlchemyError:
        return dev_store.admin_stats(str(current_user.tenant_id))["users"]


@router.get("/datasets")
def datasets(db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    _ensure_admin(current_user)
    try:
        total = db.query(func.count(Dataset.id)).filter(Dataset.tenant_id == current_user.tenant_id).scalar() or 0
        completed = (
            db.query(func.count(Dataset.id))
            .filter(Dataset.tenant_id == current_user.tenant_id, Dataset.status == "completed")
            .scalar()
            or 0
        )
        return {"total": int(total), "completed": int(completed)}
    except SQLAlchemyError:
        stats = dev_store.admin_stats(str(current_user.tenant_id))
        return {"total": stats["datasets_total"], "completed": stats["datasets_completed"]}


@router.get("/usage")
def usage(db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    _ensure_admin(current_user)
    try:
        jobs = (
            db.query(func.count(AnalysisJob.id))
            .filter(AnalysisJob.tenant_id == current_user.tenant_id)
            .scalar()
            or 0
        )
        return {"analysis_jobs": int(jobs)}
    except SQLAlchemyError:
        stats = dev_store.admin_stats(str(current_user.tenant_id))
        return {"analysis_jobs": stats["analysis_jobs"]}


@router.get("/health")
def admin_health(current_user=Depends(get_current_user)) -> dict:
    _ensure_admin(current_user)
    return {"status": "ok"}
