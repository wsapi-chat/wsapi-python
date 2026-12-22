"""
Tests for event parsing functionality.

These tests verify that the parse_event function correctly parses
webhook events into their corresponding event models.
"""

import json
from datetime import datetime, timezone

import pytest

from wsapi_client.events.factory import parse_event
from wsapi_client.models.constants.event_types import EventTypes
from wsapi_client.models.events import BaseEvent, UnknownEvent
from wsapi_client.models.events.calls.call_accept_event import CallAcceptEvent
from wsapi_client.models.events.calls.call_offer_event import CallOfferEvent
from wsapi_client.models.events.calls.call_terminate_event import CallTerminateEvent
from wsapi_client.models.events.chats.chat_picture_event import ChatPictureEvent
from wsapi_client.models.events.chats.chat_presence_event import ChatPresenceEvent
from wsapi_client.models.events.chats.chat_push_name_event import ChatPushNameEvent
from wsapi_client.models.events.chats.chat_setting_event import ChatSettingEvent
from wsapi_client.models.events.chats.chat_status_event import ChatStatusEvent
from wsapi_client.models.events.contacts.contact_event import ContactEvent
from wsapi_client.models.events.groups.group_event import GroupEvent
from wsapi_client.models.events.messages.message_delete_event import MessageDeleteEvent
from wsapi_client.models.events.messages.message_event import MessageEvent
from wsapi_client.models.events.messages.message_read_event import MessageReadEvent
from wsapi_client.models.events.messages.message_star_event import MessageStarEvent
from wsapi_client.models.events.newsletters.newsletter_event import NewsletterEvent
from wsapi_client.models.events.session import ConnectionLostEvent, ConnectionRestoredEvent
from wsapi_client.models.events.session.session_logged_error_event import SessionLoggedErrorEvent
from wsapi_client.models.events.session.session_logged_in_event import SessionLoggedInEvent
from wsapi_client.models.events.session.session_logged_out_event import SessionLoggedOutEvent
from wsapi_client.models.events.users.user_presence_event import UserPresenceEvent
from wsapi_client.sse.client import SSEClient


def make_event(event_type: str, event_data: dict) -> str:
    """Helper to create a properly formatted event JSON."""
    return json.dumps(
        {
            "eventId": "evt_123",
            "instanceId": "test-instance",
            "receivedAt": "2025-01-01T12:00:00Z",
            "eventType": event_type,
            "eventData": event_data,
        }
    )


class TestMessageEvents:
    """Tests for message-related events."""

    def test_parse_message_event(self):
        """Test parsing a text message event."""
        event_json = make_event(
            "message",
            {
                "id": "msg_123",
                "chatId": "1234567890@s.whatsapp.net",
                "sender": {"id": "1234567890@s.whatsapp.net", "isMe": False},
                "senderName": "John Doe",
                "time": "2025-01-01T12:00:00Z",
                "isGroup": False,
                "isStatus": False,
                "expiration": "0",
                "type": "text",
                "text": "Hello, World!",
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, MessageEvent)
        assert event.id == "msg_123"
        assert event.chat_id == "1234567890@s.whatsapp.net"
        assert event.sender.id == "1234567890@s.whatsapp.net"
        assert event.text == "Hello, World!"
        assert event.type == "text"

    def test_parse_message_with_mentions(self):
        """Test parsing a message with mentions."""
        event_json = make_event(
            "message",
            {
                "id": "msg_456",
                "chatId": "group@g.us",
                "sender": {"id": "1234567890@s.whatsapp.net"},
                "senderName": "John",
                "time": "2025-01-01T12:00:00Z",
                "isGroup": True,
                "isStatus": False,
                "expiration": "0",
                "type": "text",
                "text": "Hey @everyone!",
                "mentions": ["9876543210@s.whatsapp.net"],
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, MessageEvent)
        assert event.is_group is True
        assert event.mentions == ["9876543210@s.whatsapp.net"]

    def test_parse_message_read_event(self):
        """Test parsing a message read event."""
        event_json = make_event(
            "message_read",
            {
                "chatId": "1234567890@s.whatsapp.net",
                "sender": {"id": "1234567890@s.whatsapp.net"},
                "time": "2025-01-01T12:05:00Z",
                "isGroup": False,
                "isFromMe": False,
                "messageSender": {"id": "9876543210@s.whatsapp.net"},
                "receiptType": "read",
                "messageIds": ["msg_789"],
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, MessageReadEvent)
        assert event.chat_id == "1234567890@s.whatsapp.net"

    def test_parse_message_delete_event(self):
        """Test parsing a message delete event."""
        event_json = make_event(
            "message_delete",
            {
                "id": "msg_del_123",
                "chatId": "1234567890@s.whatsapp.net",
                "sender": {"id": "1234567890@s.whatsapp.net"},
                "senderName": "John Doe",
                "time": "2025-01-01T12:00:00Z",
                "isFromMe": False,
                "isDeletedForMe": True,
                "isDeletedForAll": False,
                "isStatus": False,
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, MessageDeleteEvent)
        assert event.id == "msg_del_123"

    def test_parse_message_star_event(self):
        """Test parsing a message star event."""
        event_json = make_event(
            "message_star",
            {
                "id": "msg_star_123",
                "chatId": "1234567890@s.whatsapp.net",
                "sender": {"id": "1234567890@s.whatsapp.net"},
                "time": "2025-01-01T12:00:00Z",
                "isStarred": True,
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, MessageStarEvent)
        assert event.id == "msg_star_123"


class TestSessionEvents:
    """Tests for session-related events."""

    def test_parse_logged_in_event(self):
        """Test parsing a logged in event."""
        event_json = make_event("logged_in", {"deviceId": "device_123"})

        event = parse_event(event_json)

        assert isinstance(event, SessionLoggedInEvent)
        assert event.device_id == "device_123"

    def test_parse_logged_out_event(self):
        """Test parsing a logged out event."""
        event_json = make_event("logged_out", {"reason": "user_initiated"})

        event = parse_event(event_json)

        assert isinstance(event, SessionLoggedOutEvent)

    def test_parse_login_error_event(self):
        """Test parsing a login error event."""
        event_json = make_event("login_error", {"deviceId": "device_123", "error": "connection_failed"})

        event = parse_event(event_json)

        assert isinstance(event, SessionLoggedErrorEvent)
        assert event.error == "connection_failed"


class TestConnectionEvents:
    """Tests for connection_lost and connection_restored."""

    def test_parse_connection_lost_event(self):
        event = parse_event(make_event(EventTypes.CONNECTION_LOST, {"disconnectedAt": "2026-12-22T16:03:00Z"}))

        assert isinstance(event, ConnectionLostEvent)
        assert event.disconnected_at == datetime(2026, 12, 22, 16, 3, tzinfo=timezone.utc)

    def test_parse_connection_restored_event(self):
        event = parse_event(
            make_event(
                EventTypes.CONNECTION_RESTORED,
                {"disconnectedAt": "2026-12-22T16:03:00Z", "connectedAt": "2026-12-22T16:20:00Z"},
            )
        )

        assert isinstance(event, ConnectionRestoredEvent)
        assert event.disconnected_at == datetime(2026, 12, 22, 16, 3, tzinfo=timezone.utc)
        assert event.connected_at == datetime(2026, 12, 22, 16, 20, tzinfo=timezone.utc)

    @pytest.mark.parametrize(
        "event_type,data",
        [
            ("connection_lost", {}),
            ("connection_lost", {"disconnectedAt": "not a date"}),
            ("connection_restored", {"disconnectedAt": "2026-12-22T16:03:00Z"}),
        ],
    )
    def test_invalid_payload_raises_error(self, event_type, data):
        with pytest.raises(ValueError):
            parse_event(make_event(event_type, data))


class TestUnknownEvents:
    """Event types this SDK version does not know are returned, not raised."""

    ENVELOPE = {  # noqa: RUF012
        "eventId": "evt_1",
        "instanceId": "ins_1",
        "receivedAt": "2026-12-22T16:03:00Z",
        "eventType": "brand_new_event",
        "eventData": {"someField": {"nested": [1, None]}},
    }

    def test_keeps_envelope_and_raw_data(self):
        event = parse_event(json.dumps(self.ENVELOPE))

        assert isinstance(event, UnknownEvent)
        assert isinstance(event, BaseEvent)
        assert event.event_id == "evt_1"
        assert event.instance_id == "ins_1"
        assert event.received_at == datetime(2026, 12, 22, 16, 3, tzinfo=timezone.utc)
        assert event.event_type == "brand_new_event"
        assert event.event_data == {"someField": {"nested": [1, None]}}

    @pytest.mark.parametrize("data", [None, "text", [1, 2], {}])
    def test_event_data_is_not_interpreted(self, data):
        assert parse_event(json.dumps({**self.ENVELOPE, "eventData": data})).event_data == data

    @pytest.mark.parametrize(
        "override",
        [{"receivedAt": "not a date"}, {"instanceId": None}, {"eventType": None}, {"eventType": ""}, {"eventType": 1}],
    )
    def test_invalid_envelope_raises_error(self, override):
        with pytest.raises(ValueError):
            parse_event(json.dumps({**self.ENVELOPE, **override}))

    @pytest.mark.parametrize("field", ["instanceId", "receivedAt", "eventType", "eventData"])
    def test_missing_envelope_field_raises_error(self, field):
        envelope = {k: v for k, v in self.ENVELOPE.items() if k != field}
        with pytest.raises(ValueError, match="Missing required event fields"):
            parse_event(json.dumps(envelope))

    def test_sse_client_delivers_it_to_on_event(self):
        received = []
        client = SSEClient(api_key="k", instance_id="i")
        client.on_event = received.append

        client._emit_event(json.dumps(self.ENVELOPE))

        assert [type(e) for e in received] == [UnknownEvent]


class TestCallEvents:
    """Tests for call-related events."""

    def test_parse_call_offer_event(self):
        """Test parsing a call offer event."""
        event_json = make_event(
            "call_offer",
            {
                "id": "call_123",
                "caller": {"id": "1234567890@s.whatsapp.net", "phone": "1234567890"},
                "chatId": "1234567890@s.whatsapp.net",
                "isGroup": False,
                "time": "2025-01-01T12:00:00Z",
                "isVideo": True,
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, CallOfferEvent)
        assert event.id == "call_123"
        assert event.caller.id == "1234567890@s.whatsapp.net"
        assert event.is_video is True

    def test_parse_call_accept_event(self):
        """Test parsing a call accept event."""
        event_json = make_event(
            "call_accept",
            {
                "id": "call_456",
                "caller": "1234567890@s.whatsapp.net",
                "chatId": "1234567890@s.whatsapp.net",
                "isGroup": False,
                "time": "2025-01-01T12:00:00Z",
                "isVideo": False,
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, CallAcceptEvent)
        assert event.id == "call_456"

    def test_parse_call_terminate_event(self):
        """Test parsing a call terminate event."""
        event_json = make_event(
            "call_terminate",
            {
                "id": "call_789",
                "caller": "1234567890@s.whatsapp.net",
                "chatId": "1234567890@s.whatsapp.net",
                "isGroup": False,
                "time": "2025-01-01T12:00:00Z",
                "reason": "user_hangup",
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, CallTerminateEvent)


class TestChatEvents:
    """Tests for chat-related events."""

    def test_parse_chat_presence_event(self):
        """Test parsing a chat presence event."""
        event_json = make_event(
            "chat_presence",
            {
                "id": "1234567890@s.whatsapp.net",
                "sender": {"id": "1234567890@s.whatsapp.net", "isMe": False},
                "state": "typing",
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, ChatPresenceEvent)
        assert event.id == "1234567890@s.whatsapp.net"
        assert event.state == "typing"

    def test_parse_chat_setting_event(self):
        """Test parsing a chat setting event."""
        event_json = make_event("chat_setting", {"id": "1234567890@s.whatsapp.net", "settingType": "mute"})

        event = parse_event(event_json)

        assert isinstance(event, ChatSettingEvent)
        assert event.setting_type == "mute"


class TestContactEvents:
    """Tests for contact-related events."""

    def test_parse_contact_event(self):
        """Test parsing a contact event."""
        event_json = make_event(
            "contact",
            {
                "contact": {"id": "1234567890@s.whatsapp.net", "phone": "1234567890"},
                "fullName": "John Doe",
                "inPhoneAddressBook": True,
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, ContactEvent)
        assert event.contact.id == "1234567890@s.whatsapp.net"
        assert event.full_name == "John Doe"
        assert event.in_phone_address_book is True


class TestGroupEvents:
    """Tests for group-related events."""

    def test_parse_group_event(self):
        """Test parsing a group event."""
        event_json = make_event("group", {"id": "group123@g.us", "sender": {"id": "1234567890@s.whatsapp.net"}})

        event = parse_event(event_json)

        assert isinstance(event, GroupEvent)
        assert event.id == "group123@g.us"

    def test_parse_group_event_with_description(self):
        """Test parsing a group event with description change."""
        event_json = make_event(
            "group",
            {
                "id": "group456@g.us",
                "sender": {"id": "1234567890@s.whatsapp.net"},
                "description": {"topic": "New group topic"},
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, GroupEvent)
        assert event.description is not None
        assert event.description.topic == "New group topic"

    def test_parse_group_event_with_join(self):
        """Test parsing a group event with join using Identity objects."""
        event_json = make_event(
            "group",
            {
                "id": "group789@g.us",
                "sender": {"id": "1234567890@s.whatsapp.net"},
                "join": [{"id": "9876543210@s.whatsapp.net", "phone": "9876543210"}],
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, GroupEvent)
        assert len(event.join) == 1
        assert event.join[0].id == "9876543210@s.whatsapp.net"


class TestNewsletterEvents:
    """Tests for newsletter-related events."""

    def test_parse_newsletter_event(self):
        """Test parsing a newsletter event."""
        event_json = make_event(
            "newsletter", {"id": "newsletter_123", "action": "subscribe", "name": "Test Newsletter"}
        )

        event = parse_event(event_json)

        assert isinstance(event, NewsletterEvent)
        assert event.id == "newsletter_123"
        assert event.action == "subscribe"


class TestUserEvents:
    """Tests for user-related events (as defined in OpenAPI spec)."""

    def test_parse_user_presence_event(self):
        """Test parsing a user presence event."""
        event_json = make_event(
            "user_presence",
            {
                "user": {"id": "1234567890@s.whatsapp.net", "phone": "1234567890"},
                "status": "available",
                "lastSeen": "2025-01-01T12:00:00Z",
            },
        )

        event = parse_event(event_json)

        assert isinstance(event, UserPresenceEvent)
        assert event.status == "available"

    def test_parse_chat_push_name_event(self):
        """Test parsing chat_push_name which maps to ChatPushNameEvent."""
        event_json = make_event("chat_push_name", {"user": {"id": "1234567890@s.whatsapp.net"}, "pushName": "Johnny"})

        event = parse_event(event_json)

        assert isinstance(event, ChatPushNameEvent)
        assert event.push_name == "Johnny"

    def test_parse_chat_status_event(self):
        """Test parsing chat_status which maps to ChatStatusEvent."""
        event_json = make_event("chat_status", {"user": {"id": "1234567890@s.whatsapp.net"}, "status": "Busy"})

        event = parse_event(event_json)

        assert isinstance(event, ChatStatusEvent)
        assert event.status == "Busy"

    def test_parse_chat_picture_event(self):
        """Test parsing chat_picture which maps to ChatPictureEvent."""
        event_json = make_event(
            "chat_picture",
            {"id": "1234567890@s.whatsapp.net", "sender": {"id": "1234567890@s.whatsapp.net"}, "pictureId": "pic_456"},
        )

        event = parse_event(event_json)

        assert isinstance(event, ChatPictureEvent)
        assert event.picture_id == "pic_456"


class TestEventParsingErrors:
    """Tests for event parsing error handling."""

    def test_empty_json_raises_error(self):
        """Test that empty JSON raises ValueError."""
        with pytest.raises(ValueError, match="cannot be empty"):
            parse_event("")

    def test_missing_instance_id_raises_error(self):
        """Test that missing instanceId raises ValueError."""
        event_json = json.dumps({"receivedAt": "2025-01-01T12:00:00Z", "eventType": "message", "eventData": {}})

        with pytest.raises(ValueError, match="Missing required event fields"):
            parse_event(event_json)

    def test_missing_event_type_raises_error(self):
        """Test that missing eventType raises ValueError."""
        event_json = json.dumps({"instanceId": "test", "receivedAt": "2025-01-01T12:00:00Z", "eventData": {}})

        with pytest.raises(ValueError, match="Missing required event fields"):
            parse_event(event_json)

    def test_invalid_json_raises_error(self):
        """Test that invalid JSON raises error."""
        with pytest.raises((ValueError, TypeError, KeyError)):
            parse_event("not valid json")
