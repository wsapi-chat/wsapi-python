from __future__ import annotations

from pydantic import ConfigDict

from ...entities.users.sender import Sender
from ..base_event import EventModel


class ChatPresenceEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    sender: Sender
    state: str
