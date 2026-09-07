from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal

Verdict = Literal["success", "partial", "failed", "denied", "pending"]

@dataclass(frozen=True)
class Request:
    utterance: str
    source_device: str = "alpha"
    owner: str = "jon"
    idempotency_key: str | None = None

@dataclass(frozen=True)
class Operation:
    scenario_id: str
    family: str
    title: str
    requires_beta: bool
    destructive: bool
    steps: tuple[str, ...]

@dataclass
class StepResult:
    step_id: str
    product: str
    device: str | None
    ok: bool
    summary: str
    evidence: dict[str, Any] = field(default_factory=dict)

@dataclass
class RunRecord:
    run_id: str
    utterance: str
    scenario_id: str
    idempotency_key: str
    status: Verdict
    spoken: str
    steps: list[StepResult] = field(default_factory=list)
    broken_step: str | None = None
    resumed_from: str | None = None
