# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [3.3.0] - 2026-12-22

### Added

- `connection_lost` and `connection_restored` system events: `ConnectionLostEvent` (`disconnected_at`) and `ConnectionRestoredEvent` (`disconnected_at`, `connected_at`), with the matching `EventTypes` constants. All session events can be imported from `wsapi_client.models.events.session`.
- `UnknownEvent`, importable from `wsapi_client.models.events`: the envelope of an event whose type the SDK does not know, with the original `event_type` and the uninterpreted `event_data`.
- `envelope` on every event returned by `parse_event` or passed to `SSEClient.on_event`, with `event_id`, `instance_id`, `event_type` and `received_at`. The API can deliver an event more than once with the same `event_id`; use it to discard duplicates. It is not a model field, so serialization does not change. Event models now extend `EventModel`, importable from `wsapi_client.models.events`.
- `connection_status` and `connection_status_since` on `AccountInstance` and `AccountInstanceDetail`, and the `ConnectionStatuses` constants. Both are `None` when the API does not return them, and values the SDK does not know are kept as is.

### Changed

- **`parse_event` no longer raises on an unknown `eventType`; it returns an `UnknownEvent`.** Before, a webhook built on the SDK answered with an error every time the API added an event type. `SSEClient.on_event` also receives these events; before, they were silently dropped. If you caught `ValueError` to skip unknown types, check `isinstance(event, UnknownEvent)` instead; if your handler has a final `else` that assumes a specific model, add that check before it. An invalid envelope, or an invalid payload of a known type, still raises as before.
- `openapi/wsapi-events.yml` and `openapi/wsapi-api.yml` updated with the two events and the two instance fields.

### Fixed

Typed events that required fields the API does not send, or expected another type, failed to parse. Other fields were always `None` because the model used a different name. Every field documented in `openapi/wsapi-events.yml` is now read:

- `login_error`: the payload has `id`, not `deviceId`, so every event of this type failed. `SessionLoggedErrorEvent` now has `id`; reading `device_id` and building the model with `device_id` or `deviceId` still work. Serializing the model now writes `id`.
- `call_accept` and `call_terminate`: `caller` is an identity object, so every event of these types failed. `CallAcceptEvent.caller` and `CallTerminateEvent.caller` are now an `Identity` (`id`, `lid`, `phone`, `device`), as in `CallOfferEvent`. Building the model with a string still works and sets `caller.id`; code that reads `caller` as a string must use `caller.id`.
- `message_delete`: `sender_name` and `is_from_me` are not sent and are now optional. `is_deleted_for_me`, `is_deleted_for_all` and `is_status` are omitted by the API when false, and now default to `False`.
- `message`, also inside `message_history_sync`: pinned messages (`pin.is_from_me` is not sent) and replies to a message that was not forwarded (`reply_to.is_forwarded` is omitted when false) failed. `reply_to.id`, `reply_to.sender`, `media.id`, `edit.original_message_id` and `edit.original_message_time` are now optional, and `media.file_length` defaults to `0`.
- `message_history_sync`: `messages` defaults to an empty list.
- `message_read`: `receipt_type` accepts any string, so a value the SDK does not know no longer makes the event fail. `ReceiptType` still lists the known values.
- `chat_setting`: `pin.id` is not sent and is now optional. `mute.muted_end_time` is now read from `muteEndTime`; it was always `None`.
- `group`: these fields were always `None`:
  - `link` now has `type`, `group_id`, `group_name` and `is_announcement_group`, and `unlink` has `type`, `reason` and `group_id`. The previous `group_type` and `group` can still be read, as `type` and as an `Identity` with only `id`, but they are no longer model fields: they are not serialized, and `group` is ignored when building the model.
  - `membership_approval.is_join_approval_required` is now read from `isRequired`, and `delete.deleted_reason` from `reason`.
- `mute.muted_end_time`, `membership_approval.is_join_approval_required` and `delete.deleted_reason` keep their Python names and still accept the previous JSON names; serializing with `by_alias=True` now writes the names the API uses.

## [3.2.0] - 2026-11-25

### Added

- Passkey (WebAuthn) pairing on `client.session`: `get_passkey_state`, `submit_passkey`, `request_passkey` and `confirm_passkey` (compatibility only — the server now sends the confirmation automatically), each with a `try_` variant. New models `PasskeyState`, `PasskeyChallenge`, `PasskeyAllowCredential` and the request models `PasskeyAssertion` / `PasskeyAuthenticatorResponse` (importable from `wsapi_client.models`); constants `PasskeyStatuses` and `PasskeySources`. `submit_passkey` also accepts the raw `PublicKeyCredential.toJSON()` dict.
- `SessionStatus.passkey_status` and `SessionStatus.is_passkey_pending`.
- `UserInfo.verified_name` (verified business name).

### Changed

- `get_qr_image`, `get_qr_code` and `get_pair_code` can now fail with HTTP 409 while a passkey verification step is pending; stop polling them until the step completes, fails or expires.
- `GroupCreateRequest.participants` is optional: omit it to create a group with only the paired account.
- `openapi/wsapi-api.yml` updated with the passkey endpoints and schemas, optional group participants and `UserInfo.verifiedName`.

### Fixed

- The bundled OpenAPI spec documented the `DeviceNotPaired` response with status 403; the API returns 409

## [3.1.0]

### Added

- Every request model can be imported from `wsapi_client.models`, e.g. `from wsapi_client.models import MessageSendTextRequest`. The longer per-module paths such as `wsapi_client.models.requests.messages` keep working and return the same classes.

## [3.0.0]

Breaking changes: invite-info follows GroupInfoResponse, join-link returns the created ID, and join-invite returns None. Consumers of the previous return types and invite-info fields must be updated. Development installs and builds now run from the repository root.

Moved packaging configuration to the repository root so source distributions and wheels build correctly; development installs now use `pip install -e ".[test]"` from the root. Message requests use JSON-mode serialization, including legacy datetime timestamps.

Corrected user, contact, chat, community, newsletter and media routes for normal and Try calls. Query parameters are URL encoded; instance creation accepts an optional name. Legacy message request imports accept old constructor keywords but serialize canonical REST fields; prefer the models exported by `models.requests.messages`. Invite info follows GroupInfoResponse; join-link returns its ID and join-invite returns None (204). Privacy updates/history flush retain response objects. Added context-manager support, event exports, optional ad referral (including history), and reply text.

## [1.0.10] - 2025-05-30

### Added

- Communities API client for managing WhatsApp communities
- Newsletters API client for channel management
- Status API client for posting and managing status updates

### Fixed

- Several bug fixes across existing clients
- Group events and operations improvements

## [1.0.3] - 2025-04-15

### Added

- Initial SDK release
- Messages API client (text, image, video, document, audio, sticker, location, contact, poll, reaction, reply)
- Contacts API client
- Groups API client
- Chats API client
- Users API client
- Calls API client
- Media API client
- Instance API client
- Account API client
- Session API client
- SSE client for real-time event streaming with auto-reconnect
- Webhook support via Flask integration
- Dual API pattern: exception-based and try-based methods
- Pydantic v2 models for all requests, responses, and events
- Event factory for typed event deserialization
