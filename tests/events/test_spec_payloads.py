"""Payloads as documented in openapi/wsapi-events.yml, for events that used to be rejected or lose data."""

import json
from datetime import datetime, timezone

import pytest

from wsapi_client.events.factory import parse_event
from wsapi_client.models.entities.chats.chat_mute import ChatMute
from wsapi_client.models.events.calls.call_accept_event import CallAcceptEvent
from wsapi_client.models.events.groups.group_event import GroupDelete, GroupLink, GroupMembershipApproval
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


@pytest.mark.parametrize("receipt_type", ["read", "played-self", "a_future_value"])
def test_message_read_accepts_any_receipt_type(receipt_type):
    event = parse(
        "message_read",
        {"chatId": IDENTITY["id"], "sender": SENDER, "isGroup": False, "time": TIME, "receiptType": receipt_type},
    )
    assert event.receipt_type == receipt_type


def test_message_read_still_requires_a_text_receipt_type():
    with pytest.raises(ValueError):
        parse("message_read", {"chatId": IDENTITY["id"], "sender": SENDER, "time": TIME, "receiptType": None})


def test_chat_muted():
    mute = {"isMuted": True, "muteEndTime": "2025-05-20T00:51:44.816Z"}
    event = parse("chat_setting", {"id": IDENTITY["id"], "settingType": "mute", "mute": mute})

    assert event.mute.muted_end_time == datetime(2025, 5, 20, 0, 51, 44, 816000, tzinfo=timezone.utc)
    assert set(event.mute.model_dump(by_alias=True)) == set(mute)


def parse_group(change):
    return parse("group", {"id": "1234567890-1234567890@g.us", "sender": SENDER, "timestamp": TIME, **change})


def test_group_link():
    link = {
        "type": "sub_group",
        "groupId": "9876543210-9876543210@g.us",
        "groupName": "New Subgroup",
        "isAnnouncementGroup": False,
    }
    event = parse_group({"link": link})

    assert event.link.type == event.link.group_type == "sub_group"
    assert event.link.group_id == event.link.group.id == "9876543210-9876543210@g.us"
    assert event.link.group_name == "New Subgroup"
    assert event.link.is_announcement_group is False
    assert event.link.model_dump(by_alias=True) == link


def test_group_unlink():
    unlink = {"type": "sub_group", "reason": "unlink_group", "groupId": "9876543210-9876543210@g.us"}
    event = parse_group({"unlink": unlink})

    assert event.unlink.type == event.unlink.group_type == "sub_group"
    assert event.unlink.reason == "unlink_group"
    assert event.unlink.group_id == event.unlink.group.id == "9876543210-9876543210@g.us"
    assert event.unlink.model_dump(by_alias=True) == unlink


@pytest.mark.parametrize("required", [True, False])
def test_group_membership_approval(required):
    event = parse_group({"membershipApproval": {"isRequired": required}})
    assert event.membership_approval.is_join_approval_required is required
    assert event.membership_approval.model_dump(by_alias=True) == {"isRequired": required}


def test_group_delete():
    event = parse_group({"delete": {"reason": "deleted"}})
    assert event.delete.deleted_reason == "deleted"
    assert event.delete.model_dump(by_alias=True, exclude_none=True) == {"reason": "deleted"}


def test_previous_names_are_still_accepted():
    time = datetime(2025, 5, 20, tzinfo=timezone.utc)
    for name in ("mutedEndTime", "muted_end_time"):
        assert ChatMute(**{"isMuted": True, name: time}).muted_end_time == time
    for name in ("isJoinApprovalRequired", "is_join_approval_required"):
        assert GroupMembershipApproval(**{name: True}).is_join_approval_required is True
    for name in ("deletedReason", "deleted_reason"):
        assert GroupDelete(**{name: "r"}).deleted_reason == "r"
    for name in ("groupType", "group_type"):
        assert GroupLink(**{name: "sub_group"}).type == "sub_group"
    assert GroupLink().group is None
