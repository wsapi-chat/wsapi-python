from __future__ import annotations

from pydantic import ConfigDict

from ..base_event import EventModel


class UserStatusEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    status: str
