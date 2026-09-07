from __future__ import annotations

from convolo.adapters.base import AdapterCall, AdapterEvidence

class SimulatedAdapter:
    """Default adapter. Records intended work. Never claims a live side effect."""

    def __init__(self, product: str, fail_step: str | None = None):
        self.product = product
        self.fail_step = fail_step

    def run(self, call: AdapterCall) -> AdapterEvidence:
        if self.fail_step and call.step_id == self.fail_step:
            return AdapterEvidence(
                ok=False,
                summary=f"{self.product} step {call.step_id} failed (injected break)",
                raw={"mode": "simulated", "invented_success": False, "broken": True, "device": call.device},
            )
        device_bit = f" on {call.device}" if call.device else ""
        return AdapterEvidence(
            ok=True,
            summary=f"{self.product} completed {call.step_id}{device_bit} in simulation",
            raw={"mode": "simulated", "invented_success": False, "live": False, "device": call.device},
        )
