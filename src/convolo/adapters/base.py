from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

@dataclass
class AdapterCall:
    step_id: str
    product: str
    payload: dict[str, Any]
    device: str | None = None

@dataclass
class AdapterEvidence:
    ok: bool
    summary: str
    raw: dict[str, Any]

class Adapter(Protocol):
    product: str
    def run(self, call: AdapterCall) -> AdapterEvidence: ...
