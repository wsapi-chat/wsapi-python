from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from ..users.sender import Sender


class MessageReplyTo(BaseModel):
    text: Optional[str] = None
    model_config = ConfigDict(populate_by_name=True)

    id: Optional[str] = None
    sender: Optional[Sender] = None
    is_forwarded: bool = Field(default=False, alias="isForwarded")
