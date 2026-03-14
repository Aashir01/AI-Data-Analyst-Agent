from pydantic import BaseModel, Field


class DatasetCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None


class DatasetUploadConfirm(BaseModel):
    name: str
    description: str | None = None
    source_filename: str
    storage_key: str
    mime_type: str
    file_size_bytes: int


class AnalyzeRequest(BaseModel):
    force_recompute: bool = False
