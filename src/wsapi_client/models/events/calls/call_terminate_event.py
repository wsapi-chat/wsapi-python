from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from .caller import Caller


class CallTerminateEvent(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    caller: Caller
    time: datetime
    reason: str
