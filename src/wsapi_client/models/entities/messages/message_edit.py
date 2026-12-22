from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MessageEdit(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    original_message_id: Optional[str] = Field(default=None, alias="originalMessageId")
    original_message_time: Optional[datetime] = Field(default=None, alias="originalMessageTime")
