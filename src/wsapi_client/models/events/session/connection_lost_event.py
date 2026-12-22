from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict, Field

from ..base_event import EventModel


class ConnectionLostEvent(EventModel):
    """Event emitted once per outage, when a paired instance has been disconnected from WhatsApp for 5 minutes."""

    model_config = ConfigDict(populate_by_name=True)

    disconnected_at: datetime = Field(alias="disconnectedAt")
