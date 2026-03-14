from typing import Any

from pydantic import BaseModel


class APIResponse(BaseModel):
    success: bool = True
    data: Any = None
    error: dict[str, str] | None = None
    request_id: str | None = None
