from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional, Union

from pydantic import ConfigDict, Field

from ...entities.users.sender import Sender
from ..base_event import EventModel

#: Known values, for autocompletion. The API can send others.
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
    receipt_type: Union[ReceiptType, str] = Field(alias="receiptType")
    message_ids: Optional[List[str]] = Field(default=None, alias="messageIds")
