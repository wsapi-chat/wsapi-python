from __future__ import annotations

from pydantic import AliasChoices, ConfigDict, Field

from ..base_event import EventModel


class SessionLoggedErrorEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str = Field(validation_alias=AliasChoices("id", "deviceId", "device_id"))
    error: str

    @property
    def device_id(self) -> str:
        """Same as ``id``, the name of this field up to 3.2.0."""
        return self.id
