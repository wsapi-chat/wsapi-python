from __future__ import annotations

from datetime import datetime

from pydantic import ConfigDict

from ..base_event import EventModel
from .caller import Caller


class CallAcceptEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    caller: Caller
    time: datetime
