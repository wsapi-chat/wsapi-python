from __future__ import annotations

from typing import Optional

from pydantic import ConfigDict

from ...entities.groups.group_info import Identity
from ..base_event import EventModel


class ChatStatusEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    user: Optional[Identity] = None
    status: Optional[str] = None
