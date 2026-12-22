from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict, Field

from ..base_event import EventModel


class ConnectionRestoredEvent(EventModel):
    """Event emitted when the connection is back, only after a ``connection_lost`` event.

    It is not emitted if the instance is unpaired during the outage; ``logged_out`` ends the outage instead.
    """

    model_config = ConfigDict(populate_by_name=True)

    disconnected_at: datetime = Field(alias="disconnectedAt")
    connected_at: datetime = Field(alias="connectedAt")
