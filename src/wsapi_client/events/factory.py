from __future__ import annotations

from typing import Any, Dict, Type

from pydantic import TypeAdapter

from ..models.events.base_event import BaseEvent
from ..models.events.calls.call_accept_event import CallAcceptEvent
from ..models.events.calls.call_offer_event import CallOfferEvent
from ..models.events.calls.call_terminate_event import CallTerminateEvent
from ..models.events.chats.chat_picture_event import ChatPictureEvent
from ..models.events.chats.chat_presence_event import ChatPresenceEvent
from ..models.events.chats.chat_push_name_event import ChatPushNameEvent
from ..models.events.chats.chat_setting_event import ChatSettingEvent
from ..models.events.chats.chat_status_event import ChatStatusEvent
from ..models.events.contacts.contact_event import ContactEvent
from ..models.events.groups.group_event import GroupEvent
from ..models.events.messages.message_delete_event import MessageDeleteEvent
from ..models.events.messages.message_event import MessageEvent
from ..models.events.messages.message_history_sync_event import MessageHistorySyncEvent
from ..models.events.messages.message_read_event import MessageReadEvent
from ..models.events.messages.message_star_event import MessageStarEvent
from ..models.events.newsletters.newsletter_event import NewsletterEvent
from ..models.events.session.connection_lost_event import ConnectionLostEvent
from ..models.events.session.connection_restored_event import ConnectionRestoredEvent
from ..models.events.session.initial_sync_finished_event import InitialSyncFinishedEvent
from ..models.events.session.session_logged_error_event import SessionLoggedErrorEvent
from ..models.events.session.session_logged_in_event import SessionLoggedInEvent
from ..models.events.session.session_logged_out_event import SessionLoggedOutEvent
from ..models.events.unknown_event import UnknownEvent
from ..models.events.users.user_presence_event import UserPresenceEvent

_EVENT_TYPES: Dict[str, Type[Any]] = {
    # Session events
    "logged_in": SessionLoggedInEvent,
    "logged_out": SessionLoggedOutEvent,
    "login_error": SessionLoggedErrorEvent,
    "initial_sync_finished": InitialSyncFinishedEvent,
    "connection_lost": ConnectionLostEvent,
    "connection_restored": ConnectionRestoredEvent,
    # Chat events
    "chat_presence": ChatPresenceEvent,
    "chat_setting": ChatSettingEvent,
    "chat_push_name": ChatPushNameEvent,
    "chat_status": ChatStatusEvent,
    "chat_picture": ChatPictureEvent,
    # Message events
    "message": MessageEvent,
    "message_delete": MessageDeleteEvent,
    "message_history_sync": MessageHistorySyncEvent,
    "message_read": MessageReadEvent,
    "message_star": MessageStarEvent,
    # Contact events
    "contact": ContactEvent,
    # Group events
    "group": GroupEvent,
    # Newsletter events
    "newsletter": NewsletterEvent,
    # User events
    "user_presence": UserPresenceEvent,
    # Call events
    "call_offer": CallOfferEvent,
    "call_accept": CallAcceptEvent,
    "call_terminate": CallTerminateEvent,
}


def parse_event(raw_json: str) -> BaseEvent:
    """Parse a webhook or SSE event into its typed model.

    An event type this SDK version does not know is returned as an ``UnknownEvent``. An invalid envelope, or an
    invalid payload of a known type, raises ``ValueError`` (pydantic's ``ValidationError`` is a subclass).
    """
    import json

    if not raw_json:
        raise ValueError("JSON cannot be empty")
    obj = json.loads(raw_json)

    # Validate base props
    if "receivedAt" not in obj or "instanceId" not in obj or "eventType" not in obj or "eventData" not in obj:
        raise ValueError("Missing required event fields")

    event_type = obj["eventType"]
    if not isinstance(event_type, str) or not event_type:
        raise ValueError(f"Invalid event type: {event_type!r}")

    data = obj["eventData"]

    # Deserialize payload; unknown types keep it uninterpreted, next to the envelope
    model = _EVENT_TYPES.get(event_type)
    payload: Any = UnknownEvent.model_validate(obj) if model is None else TypeAdapter(model).validate_python(data)

    # Inject base props for convenience if payload doesn't derive BaseEvent
    base_data = {
        "instanceId": obj["instanceId"],
        "receivedAt": obj["receivedAt"],
        "eventType": event_type,
    }
    if "eventId" in obj:
        base_data["eventId"] = obj["eventId"]

    base = BaseEvent.model_validate(base_data)

    # Attach base info dynamically
    # For now, return the payload; callers can use base separately if needed.
    # Future: create a wrapper type with .base and .data
    payload._base = base
    return payload
