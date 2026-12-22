from __future__ import annotations


class ConnectionStatuses:
    """Known values of ``AccountInstance.connection_status`` and ``AccountInstanceDetail.connection_status``."""

    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    #: The connection could not be checked.
    UNKNOWN = "unknown"
