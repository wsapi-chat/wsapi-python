from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MessagePin(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    message_id: str = Field(alias="messageId")
    is_from_me: Optional[bool] = Field(default=None, alias="isFromMe")
    pinned: bool
    expiration: str
