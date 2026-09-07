from pathlib import Path
from convolo.models import Request
from convolo.resolver import resolve
from convolo.runtime import Runtime

def test_resolve_phone_handoff():
    op = resolve(Request("Put the draft on Beta after Grok Bot prepares it"))
    assert op.scenario_id == "personal.phone.alpha_to_beta_inject"
    assert op.requires_beta is True

def test_closed_loop_success(tmp_path: Path):
    run = Runtime(tmp_path / "ledger.sqlite").handle(
        Request("Speak on Alpha, have Grok Bot draft, put the draft on Beta")
    )
    assert run.status == "success"
    assert [s.step_id for s in run.steps][-1] == "alpha.receive"
    assert any(s.device == "beta" and s.ok for s in run.steps)

def test_repeat_same_key_does_not_mutate_again(tmp_path: Path):
    ledger = tmp_path / "ledger.sqlite"
    runtime = Runtime(ledger)
    first = runtime.handle(Request("Put the result on Beta", idempotency_key="k1"))
    second = runtime.handle(Request("Put the result on Beta", idempotency_key="k1"))
    assert first.status == second.status == "success"
    assert "already completed" in second.spoken.lower()

def test_reboot_resume_and_honest_failure(tmp_path: Path):
    ledger = tmp_path / "ledger.sqlite"
    failed = Runtime(ledger, fail_step="beta.inject").handle(
        Request("Handoff to the other phone", idempotency_key="reboot")
    )
    assert failed.status == "failed"
    assert "did not complete" in failed.spoken.lower()
    resumed = Runtime(ledger).handle(
        Request("Handoff to the other phone", idempotency_key="reboot")
    )
    assert resumed.status == "success"
    assert resumed.resumed_from == failed.run_id

def test_destructive_send_denied_without_approval(tmp_path: Path):
    run = Runtime(tmp_path / "l.sqlite").handle(Request("Draft a reply and send the email"))
    assert run.status == "denied"
