from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict, Field

from ...entities.users.sender import Sender
from ..base_event import EventModel


class MessageStarEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    chat_id: str = Field(alias="chatId")
    sender: Sender
    time: datetime
    is_starred: bool = Field(alias="isStarred")
