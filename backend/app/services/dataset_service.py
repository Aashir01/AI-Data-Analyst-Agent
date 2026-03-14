from datetime import datetime
from uuid import uuid4

from sqlalchemy.orm import Session

from app.models.dataset import Dataset
from app.models.user import User
from app.schemas.dataset import DatasetUploadConfirm


def build_storage_key(user: User, source_filename: str) -> str:
    date_prefix = datetime.utcnow().strftime("%Y/%m/%d")
    return f"{user.tenant_id}/{date_prefix}/{uuid4()}-{source_filename}"


def create_dataset_record(db: Session, user: User, payload: DatasetUploadConfirm) -> Dataset:
    dataset = Dataset(
        tenant_id=user.tenant_id,
        uploaded_by_user_id=user.id,
        name=payload.name,
        description=payload.description,
        source_filename=payload.source_filename,
        storage_key=payload.storage_key,
        mime_type=payload.mime_type,
        file_size_bytes=payload.file_size_bytes,
        status="uploaded",
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset
