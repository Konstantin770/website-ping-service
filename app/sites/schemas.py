from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class SiteCreate(BaseModel):
    url: str = Field(max_length=2048)


class SiteCreated(BaseModel):
    id: int
    url: str


class SiteResponse(SiteCreated):
    status: Literal["up", "down", "unknown"]
    checked_at: datetime | None = None
