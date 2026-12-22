from __future__ import annotations

from typing import Optional

from pydantic import ConfigDict, Field

from ...entities.groups.group_info import Identity
from ..base_event import EventModel


class UserPresenceEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    user: Optional[Identity] = None
    status: Optional[str] = None
    last_seen: Optional[str] = Field(None, alias="lastSeen")
