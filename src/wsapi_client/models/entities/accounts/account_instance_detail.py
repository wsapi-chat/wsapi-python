from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .account_instance_settings import AccountInstanceSettings


class AccountInstanceDetail(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    name: Optional[str] = None
    has_api_key: Optional[bool] = Field(None, alias="hasApiKey")
    settings: Optional[AccountInstanceSettings] = None
    status: Optional[str] = None
    device_id: Optional[str] = Field(None, alias="deviceId")
    created: Optional[str] = None
    connection_status: Optional[str] = Field(None, alias="connectionStatus")
    """Whether the instance is connected to WhatsApp (see ``ConnectionStatuses``); ``status`` says whether it is paired.

    ``None`` when the instance is not paired, has not been checked yet, or the API does not return the field.
    """
    connection_status_since: Optional[str] = Field(None, alias="connectionStatusSince")
    """When ``connection_status`` was detected, accurate to about a minute."""
