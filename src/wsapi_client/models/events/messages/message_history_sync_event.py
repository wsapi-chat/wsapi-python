from __future__ import annotations

from typing import List, Optional

from pydantic import ConfigDict, Field

from ..base_event import EventModel
from .message_event import MessageEvent


class MessageHistorySyncEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    chat_id: Optional[str] = Field(None, alias="chatId")
    messages: List[MessageEvent] = Field(default_factory=list)
