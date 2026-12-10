
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


class ErrorEvent(SQLModel, table=True):
    id: UUID = Field(
        default_factory=uuid4,
        primary_key=True,
    )
    repository_url: str = Field(
        index=True,
        max_length=500,
    )
    base_sha: str = Field(
        max_length=40,
        index=True,
    )

    exception_type: str = Field(
        max_length=255,
    )
    exception_message: str

    stacktrace: str
    request_method: str | None = Field(
        default=None,
        max_length=10,
    )
    request_path: str | None = Field(
        default=None,
        max_length=500,
    )
    release: str | None = Field(
        default=None,
        max_length=100,
    )
    environment: str | None = Field(
        default=None,
        max_length=100,
    )
    event_payload: dict[str, Any] = Field(
        sa_column=Column(JSONB, nullable=False)
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        index=True,
    )

