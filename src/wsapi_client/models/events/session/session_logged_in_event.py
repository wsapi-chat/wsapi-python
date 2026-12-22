from __future__ import annotations

from pydantic import ConfigDict, Field

from ..base_event import EventModel


class SessionLoggedInEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    device_id: str = Field(alias="deviceId")
