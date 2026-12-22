from __future__ import annotations

from pydantic import ConfigDict, Field

from ..base_event import EventModel


class UserPushNameEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    push_name: str = Field(alias="pushName")
