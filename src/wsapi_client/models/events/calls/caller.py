from __future__ import annotations

from typing import Any

from pydantic import BeforeValidator
from typing_extensions import Annotated

from ...entities.groups.group_info import Identity


def _from_id(value: Any) -> Any:
    return {"id": value} if isinstance(value, str) else value


#: The API sends an identity object. A plain ID string, the type of ``caller`` up to 3.2.0, is still accepted.
Caller = Annotated[Identity, BeforeValidator(_from_id)]
