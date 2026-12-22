from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import ConfigDict, Field

from ...entities.users.sender import Sender
from ..base_event import EventModel


class MessageDeleteEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    chat_id: str = Field(alias="chatId")
    sender: Sender
    sender_name: Optional[str] = Field(default=None, alias="senderName")
    time: datetime
    is_from_me: Optional[bool] = Field(default=None, alias="isFromMe")
    is_deleted_for_me: bool = Field(default=False, alias="isDeletedForMe")
    is_deleted_for_all: bool = Field(default=False, alias="isDeletedForAll")
    is_status: bool = Field(default=False, alias="isStatus")
