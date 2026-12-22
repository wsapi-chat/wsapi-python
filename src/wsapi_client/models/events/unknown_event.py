from __future__ import annotations

from typing import Any

from pydantic import Field

from .base_event import BaseEvent


class UnknownEvent(BaseEvent):
    """An event whose ``eventType`` this SDK version does not know.

    It carries the full envelope; ``event_type`` is the original value and ``event_data`` the uninterpreted payload.
    """

    event_data: Any = Field(alias="eventData")
