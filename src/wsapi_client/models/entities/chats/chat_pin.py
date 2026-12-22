from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ChatPin(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: Optional[str] = None
    is_pinned: bool = Field(alias="isPinned")
