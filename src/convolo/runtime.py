from __future__ import annotations

import hashlib
import uuid
from pathlib import Path
from convolo.adapters.base import AdapterCall
from convolo.adapters.simulated import SimulatedAdapter
from convolo.council import product_for_step
from convolo.ledger import Ledger, status_from_steps
from convolo.models import Request, RunRecord, StepResult
from convolo.policy import PolicyDenied, evaluate
from convolo.resolver import resolve

def _key(request: Request, scenario_id: str) -> str:
    if request.idempotency_key:
        return request.idempotency_key
    digest = hashlib.sha256(f"{request.utterance}|{scenario_id}".encode()).hexdigest()[:16]
    return f"auto-{digest}"

def _speak(run: RunRecord) -> str:
    if run.status == "success":
        last = run.steps[-1].summary if run.steps else "no steps"
        extra = " Beta produced captured evidence. Alpha has the result." if any(s.device == "beta" for s in run.steps) else ""
        return f"Completed {run.scenario_id}. {last}.{extra} This is what actually happened, from recorded step evidence."
    if run.status == "denied":
        return run.spoken
    failed = next((s for s in run.steps if not s.ok), None)
    if failed:
        done = [s.step_id for s in run.steps if s.ok]
        return (
            f"Did not complete {run.scenario_id}. Failed at {failed.step_id} ({failed.product}): {failed.summary}. "
            f"Finished steps: {', '.join(done) or 'none'}. Nothing after the failure was treated as done."
        )
    return f"Did not complete {run.scenario_id}."

class Runtime:
    def __init__(self, ledger_path: Path, fail_step: str | None = None):
        self.ledger = Ledger(ledger_path)
        self.fail_step = fail_step
        self.adapters = {}

    def _adapter(self, product: str) -> SimulatedAdapter:
        adapter = self.adapters.get(product)
        if adapter is None:
            adapter = SimulatedAdapter(product, fail_step=self.fail_step)
            self.adapters[product] = adapter
        return adapter

    def handle(self, request: Request, approved: bool = False) -> RunRecord:
        operation = resolve(request)
        key = _key(request, operation.scenario_id)
        existing = self.ledger.find_by_key(key)
        if existing and existing.status == "success":
            existing.resumed_from = existing.run_id
            existing.spoken = "Same idempotency key already completed. Reusing prior evidence instead of repeating the mutation. " + existing.spoken
            return existing
        try:
            evaluate(request, operation, approved=approved)
        except PolicyDenied as exc:
            run = RunRecord(run_id=str(uuid.uuid4()), utterance=request.utterance, scenario_id=operation.scenario_id,
                            idempotency_key=key, status="denied", spoken=f"Denied. {exc}")
            self.ledger.save(run)
            return run
        prior_ok = []
        resumed_from = None
        if existing and existing.status == "failed":
            prior_ok = [s for s in existing.steps if s.ok]
            resumed_from = existing.run_id
        run = RunRecord(run_id=str(uuid.uuid4()), utterance=request.utterance, scenario_id=operation.scenario_id,
                        idempotency_key=key, status="pending", spoken="", steps=list(prior_ok),
                        broken_step=self.fail_step, resumed_from=resumed_from)
        already = {s.step_id for s in run.steps}
        payload = {"utterance": request.utterance, "source": request.source_device}
        for step_id in operation.steps:
            if step_id in already:
                continue
            service = product_for_step(step_id)
            device = "alpha" if step_id.startswith("alpha.") else "beta" if step_id.startswith("beta.") else None
            evidence = self._adapter(service.product).run(AdapterCall(step_id=step_id, product=service.product, payload=payload, device=device))
            result = StepResult(step_id=step_id, product=service.product, device=device, ok=evidence.ok, summary=evidence.summary, evidence=evidence.raw)
            run.steps.append(result)
            self.ledger.save(run)
            if not result.ok:
                break
            payload = {**payload, "last_step": step_id, "last_summary": result.summary}
        run.status = status_from_steps(run.steps)
        run.spoken = _speak(run)
        self.ledger.save(run)
        return run
