from __future__ import annotations

from pydantic import ConfigDict

from ..base_event import EventModel


class InitialSyncFinishedEvent(EventModel):
    """Event emitted when the initial sync is finished. Event data is empty."""

    model_config = ConfigDict(populate_by_name=True)
