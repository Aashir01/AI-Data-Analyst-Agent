from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.dataset import Dataset
from app.schemas.dataset import DatasetUploadConfirm
from app.services import dev_store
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
    name: str = Form(...),
    description: str | None = Form(None),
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
    try:
        dataset = create_dataset_record(db, current_user, payload)
        return {"dataset_id": str(dataset.id), "status": dataset.status}
    except SQLAlchemyError:
        dataset = dev_store.create_dataset(
            tenant_id=str(current_user.tenant_id),
            user_id=str(current_user.id),
            name=payload.name,
            description=payload.description,
            source_filename=payload.source_filename,
            storage_key=payload.storage_key,
            mime_type=payload.mime_type,
            file_size_bytes=payload.file_size_bytes,
        )
        return {"dataset_id": dataset["id"], "status": dataset["status"]}


@router.post("/confirm-upload")
def confirm_upload(
    payload: DatasetUploadConfirm,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    try:
        dataset = create_dataset_record(db, current_user, payload)
        return {"dataset_id": str(dataset.id), "status": dataset.status}
    except SQLAlchemyError:
        dataset = dev_store.create_dataset(
            tenant_id=str(current_user.tenant_id),
            user_id=str(current_user.id),
            name=payload.name,
            description=payload.description,
            source_filename=payload.source_filename,
            storage_key=payload.storage_key,
            mime_type=payload.mime_type,
            file_size_bytes=payload.file_size_bytes,
        )
        return {"dataset_id": dataset["id"], "status": dataset["status"]}


@router.get("")
def list_datasets(db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> list[dict]:
    try:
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
    except SQLAlchemyError:
        rows = dev_store.list_datasets(str(current_user.tenant_id))
        return [
            {
                "id": d["id"],
                "name": d["name"],
                "status": d["status"],
                "rows": d.get("row_count"),
                "columns": d.get("column_count"),
                "created_at": d.get("created_at"),
            }
            for d in rows
        ]


@router.get("/{dataset_id}")
def get_dataset(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    try:
        row = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        row = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not row:
        raise HTTPException(status_code=404, detail="Dataset not found")

    getv = (lambda x: getattr(row, x)) if hasattr(row, "id") else (lambda x: row.get(x))
    return {
        "id": str(getv("id")),
        "name": getv("name"),
        "description": getv("description"),
        "source_filename": getv("source_filename"),
        "storage_key": getv("storage_key"),
        "status": getv("status"),
        "schema": getv("schema_json"),
        "profile": getv("profile_json"),
    }


@router.get("/{dataset_id}/preview")
def preview_dataset(dataset_id: UUID, db: Session = Depends(get_db), current_user=Depends(get_current_user)) -> dict:
    try:
        row = (
            db.query(Dataset)
            .filter(Dataset.id == dataset_id, Dataset.tenant_id == current_user.tenant_id)
            .first()
        )
    except SQLAlchemyError:
        row = dev_store.get_dataset(str(dataset_id), str(current_user.tenant_id))
    if not row:
        raise HTTPException(status_code=404, detail="Dataset not found")

    storage_key = row.storage_key if hasattr(row, "storage_key") else row.get("storage_key")
    local = Path("uploads") / storage_key.replace("/", "_")
    if not local.exists():
        return {"columns": [], "rows": [], "note": "Local preview file not found in dev mode"}

    import pandas as pd

    df = pd.read_csv(local) if local.suffix.lower() == ".csv" else pd.read_excel(local)
    return {"columns": list(df.columns), "rows": df.head(25).to_dict(orient="records")}
