from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.dataset import Dataset
from app.schemas.dataset import DatasetUploadConfirm
from app.services.dataset_service import build_storage_key, create_dataset_record

router = APIRouter()


@router.post("/upload-url")
def upload_url(filename: str, current_user=Depends(get_current_user)) -> dict:
    key = build_storage_key(current_user, filename)
    return {
        "storage_key": key,
        "upload_url": f"/fake-upload/{key}",
        "note": "Replace with signed S3 URL in production",
    }


@router.post("/upload")
async def upload_dataset_file(
    name: str,
    description: str | None = None,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".csv", ".xlsx", ".xls"}:
        raise HTTPException(status_code=400, detail="Only CSV and Excel files are allowed")

    storage_key = build_storage_key(current_user, file.filename or "dataset.csv")
    local_dir = Path("uploads")
    local_dir.mkdir(parents=True, exist_ok=True)
    local_file = local_dir / storage_key.replace("/", "_")
    content = await file.read()
    local_file.write_bytes(content)

    payload = DatasetUploadConfirm(
        name=name,
        description=description,
        source_filename=file.filename or "dataset",
        storage_key=storage_key,
        mime_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(content),
    )
    dataset = create_dataset_record(db, current_user, payload)
    return {"dataset_id": str(dataset.id), "status": dataset.status}


@router.post("/confirm-upload")
def confirm_upload(
    payload: DatasetUploadConfirm,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    dataset = create_dataset_record(db, current_user, payload)
    return {"dataset_id": str(dataset.id), "status": dataset.status}


@router.get("")
def list_datasets(db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[dict]:
    rows = (
        db.query(Dataset)
        .filter(Dataset.tenant_id == current_user.tenant_id)
        .order_by(Dataset.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(d.id),
            "name": d.name,
            "status": d.status,
            "rows": d.row_count,
            "columns": d.column_count,
            "created_at": d.created_at,
        }
        for d in rows
    ]


@router.get("/{dataset_id}")
def get_dataset(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    row = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        "id": str(row.id),
        "name": row.name,
        "description": row.description,
        "source_filename": row.source_filename,
        "storage_key": row.storage_key,
        "status": row.status,
        "schema": row.schema_json,
        "profile": row.profile_json,
    }


@router.get("/{dataset_id}/preview")
def preview_dataset(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    row = (
        db.query(Dataset)
        .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="Dataset not found")

    local = Path("uploads") / row.storage_key.replace("/", "_")
    if not local.exists():
        return {"columns": [], "rows": [], "note": "Local preview file not found in dev mode"}

    import pandas as pd

    df = pd.read_csv(local) if local.suffix.lower() == ".csv" else pd.read_excel(local)
    return {"columns": list(df.columns), "rows": df.head(25).to_dict(orient="records")}
