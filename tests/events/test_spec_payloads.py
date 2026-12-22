"""Payloads as documented in openapi/wsapi-events.yml, for events that used to be rejected."""

import json

import pytest

from wsapi_client.events.factory import parse_event
from wsapi_client.models.events.calls.call_accept_event import CallAcceptEvent
from wsapi_client.models.events.session import SessionLoggedErrorEvent

TIME = "2025-05-19T00:51:44.816Z"
IDENTITY = {"id": "1234567890@s.whatsapp.net", "lid": "12345678901234@lid", "phone": "1234567890"}
SENDER = {**IDENTITY, "isMe": False}
MESSAGE = {"id": "0123456789012345", "time": TIME, "chatId": IDENTITY["id"], "sender": SENDER, "isGroup": False}


def parse(event_type, data):
    return parse_event(
        json.dumps(
            {
                "eventId": "evt_0123456789012345",
                "instanceId": "ins_ABCdefGHIjk",
                "receivedAt": TIME,
                "eventType": event_type,
                "eventData": data,
            }
        )
    )


def test_login_error():
    event = parse(
        "login_error",
        {"id": "1234567890:12@s.whatsapp.net", "error": "connection timeout: failed to pair device"},
    )

    assert event.id == "1234567890:12@s.whatsapp.net"
    assert event.device_id == event.id
    assert event.error == "connection timeout: failed to pair device"
    assert event.model_dump(by_alias=True) == {"id": event.id, "error": event.error}


@pytest.mark.parametrize("field", ["id", "deviceId", "device_id"])
def test_login_error_accepts_the_old_field_names(field):
    event = SessionLoggedErrorEvent(**{field: "dev", "error": "e"})
    assert event.id == event.device_id == "dev"


def test_login_error_still_requires_an_id():
    with pytest.raises(ValueError):
        parse("login_error", {"error": "e"})


@pytest.mark.parametrize("event_type,extra", [("call_accept", {}), ("call_terminate", {"reason": "ended"})])
def test_call_events_have_an_identity_as_caller(event_type, extra):
    event = parse(event_type, {"id": "call_123", "caller": IDENTITY, "time": TIME, **extra})
    assert event.caller.id == IDENTITY["id"]
    assert event.caller.phone == "1234567890"


def test_call_event_accepts_a_caller_id():
    assert CallAcceptEvent(id="c", caller="u", time=TIME).caller.id == "u"


def test_message_delete():
    event = parse(
        "message_delete",
        {
            "id": "0123456789012345",
            "chatId": IDENTITY["id"],
            "sender": SENDER,
            "time": TIME,
            "isDeletedForAll": True,
        },
    )
    assert event.is_deleted_for_all is True
    assert event.is_deleted_for_me is False
    assert event.is_status is False
    assert event.is_from_me is None
    assert event.sender_name is None


def test_chat_pinned():
    event = parse("chat_setting", {"id": IDENTITY["id"], "settingType": "pin", "pin": {"isPinned": True}})
    assert event.pin.is_pinned is True


@pytest.mark.parametrize("history", [False, True])
@pytest.mark.parametrize(
    "content",
    [
        {"type": "pinInChat", "pin": {"pinned": True, "messageId": "0123456789012346", "expiration": "24h"}},
        {"type": "text", "text": "Hi", "replyTo": {"id": "0123456789012346", "sender": SENDER, "text": "Hello"}},
        {"type": "text", "text": "Hi", "replyTo": {"text": "Hello"}},
        {"type": "text", "text": "Hi", "isEdit": True, "edit": {}},
        {"type": "media", "media": {"mediaType": "image"}},
    ],
)
def test_message_with_omitted_fields(content, history):
    message = {**MESSAGE, **content}
    event = parse(
        "message_history_sync" if history else "message",
        {"chatId": IDENTITY["id"], "messages": [message]} if history else message,
    )
    parsed = event.messages[0] if history else event
    assert parsed.id == MESSAGE["id"]
    if parsed.reply_to:
        assert parsed.reply_to.is_forwarded is False


def test_history_sync_without_messages():
    assert parse("message_history_sync", {"chatId": IDENTITY["id"]}).messages == []
