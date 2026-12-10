from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ErrorEventCreate(BaseModel):
    repository_url: str = Field(max_length=500)

    base_sha: str = Field(
        min_length=7,
        max_length=40,
        pattern=r"^[a-fA-F0-9]+$",
    )

    exception_type: str = Field(max_length=255)
    exception_message: str
    stacktrace: str
    request_method: str | None = None
    request_path: str | None = None
    release: str | None = None
    environment: str | None = None
    event_payload: dict[str, Any]


class ErrorEventRead(BaseModel):
    id: UUID
    repository_url: str
    base_sha: str
    exception_type: str
    exception_message: str
    stacktrace: str
    request_method: str | None
    request_path: str | None
    release: str | None
    environment: str | None
    event_payload: dict[str, Any]
    created_at: datetime

