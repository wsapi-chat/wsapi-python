"""The envelope is readable on every event, without changing the payload models."""

import copy
import importlib
import json
import pickle
import pkgutil
from datetime import datetime, timezone

import pytest

import wsapi_client.models.events as events_pkg
from wsapi_client.events.factory import _EVENT_TYPES, parse_event
from wsapi_client.models.events import BaseEvent, EventModel, UnknownEvent
from wsapi_client.models.events.session import ConnectionLostEvent
from wsapi_client.sse.client import SSEClient

LOST = {"disconnectedAt": "2026-12-22T16:03:00Z"}


def raw_event(event_type, data, **envelope):
    return json.dumps(
        {
            "eventId": "evt_1",
            "instanceId": "ins_1",
            "receivedAt": "2026-12-22T16:08:00Z",
            "eventType": event_type,
            "eventData": data,
            **envelope,
        }
    )


@pytest.mark.parametrize(
    "event_type,data",
    [("connection_lost", LOST), ("initial_sync_finished", {}), ("group", {"id": "g"}), ("brand_new_event", {"id": 1})],
)
def test_envelope(event_type, data):
    envelope = parse_event(raw_event(event_type, data)).envelope

    assert type(envelope) is BaseEvent
    assert envelope.event_id == "evt_1"
    assert envelope.instance_id == "ins_1"
    assert envelope.event_type == event_type
    assert envelope.received_at == datetime(2026, 12, 22, 16, 8, tzinfo=timezone.utc)


def test_payload_id_is_not_the_event_id():
    event = parse_event(raw_event("login_error", {"id": "dev", "error": "e"}))
    assert (event.id, event.envelope.event_id) == ("dev", "evt_1")


def test_every_event_model_has_an_envelope_and_no_field_hides_it():
    classes = set(_EVENT_TYPES.values()) | {UnknownEvent}
    for info in pkgutil.walk_packages(events_pkg.__path__, events_pkg.__name__ + "."):
        module = importlib.import_module(info.name)
        classes |= {c for n, c in vars(module).items() if isinstance(c, type) and n.endswith("Event")}
    for cls in classes:
        assert issubclass(cls, EventModel), cls
        assert "envelope" not in cls.model_fields, cls


def test_serialization_and_equality_ignore_the_envelope():
    event = parse_event(raw_event("connection_lost", LOST))
    built = ConnectionLostEvent.model_validate(LOST)

    assert event.model_dump() == built.model_dump()
    assert (
        event.model_dump_json(by_alias=True)
        == built.model_dump_json(by_alias=True)
        == json.dumps(LOST).replace(" ", "")
    )
    assert repr(event) == repr(built)
    assert event == built


def test_unknown_event_serialization_is_the_original_event():
    raw = raw_event("brand_new_event", {"a": 1})
    assert json.loads(parse_event(raw).model_dump_json(by_alias=True)) == json.loads(raw)


def test_copies_keep_the_envelope():
    event = parse_event(raw_event("connection_lost", LOST))
    for clone in (event.model_copy(), copy.deepcopy(event), pickle.loads(pickle.dumps(event))):
        assert clone.envelope.event_id == "evt_1"


def test_models_built_by_hand():
    assert ConnectionLostEvent.model_validate(LOST).envelope is None
    unknown = UnknownEvent(instance_id="i", received_at=LOST["disconnectedAt"], event_type="t", event_data=None)
    assert unknown.envelope.instance_id == "i"


def test_sse_events_have_an_envelope():
    received = []
    client = SSEClient(api_key="k", instance_id="i")
    client.on_event = received.append

    client._emit_event(raw_event("connection_lost", LOST))

    assert received[0].envelope.event_id == "evt_1"
