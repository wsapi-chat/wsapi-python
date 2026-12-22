from __future__ import annotations

from pydantic import ConfigDict, Field

from ...entities.users.sender import Sender
from ..base_event import EventModel


class UserPictureEvent(EventModel):
    model_config = ConfigDict(populate_by_name=True)

    id: str
    sender: Sender
    picture_id: str = Field(alias="pictureId")
