from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class EventModel(BaseModel):
    """Base of every event model returned by ``parse_event``."""

    @property
    def envelope(self) -> Optional[BaseEvent]:
        """The envelope the event arrived in: ``event_id``, ``instance_id``, ``event_type`` and ``received_at``.

        ``None`` on a model that was not returned by ``parse_event``, such as one you built yourself or a message
        inside a ``MessageHistorySyncEvent``. It is not a model field, so it is not serialized.
        """
        # Kept out of the pydantic fields and private attributes so that dumps and comparisons ignore it.
        return self.__dict__.get("_base")


class BaseEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    instance_id: str = Field(alias="instanceId")
    received_at: datetime = Field(alias="receivedAt")
    event_type: str = Field(alias="eventType")
    event_id: Optional[str] = Field(default=None, alias="eventId")

    @property
    def envelope(self) -> BaseEvent:
        """The envelope of the event. See ``EventModel.envelope``."""
        return self.__dict__.get("_base") or self
