from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import ConfigDict, Field

from ...entities.users.sender import Sender
from ..base_event import EventModel

ReceiptType = Literal[
    "delivered",
    "read",
    "played",
    "readSelf",
    "sender",
    "retry",
    "serverError",
    "inactive",
    "peerMsg",
    "historySync",
]


class MessageReadEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    chat_id: str = Field(alias="chatId")
    sender: Sender
    time: datetime
    is_group: Optional[bool] = Field(default=None, alias="isGroup")
    message_sender: Optional[Sender] = Field(default=None, alias="messageSender")
    receipt_type: ReceiptType = Field(alias="receiptType")
    message_ids: Optional[List[str]] = Field(default=None, alias="messageIds")
