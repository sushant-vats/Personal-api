from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ItemIn(BaseModel):
    source: str
    type: str
    external_id: str
    title: str | None = None
    content: str | None = None
    timestamp: datetime
    participants: list[str] = Field(default_factory=list)
    url: str | None = None
    raw: dict[str, Any] | None = None


class ItemOut(ItemIn):
    id: int