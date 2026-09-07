from __future__ import annotations

import argparse
from pathlib import Path

from convolo.models import Request
from convolo.runtime import Runtime

DEFAULT_LEDGER = Path.home() / ".convolo" / "ledger.sqlite"

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="convolo", description="Personal ConvoLO runtime")
    sub = parser.add_subparsers(dest="cmd", required=True)
    demo = sub.add_parser("demo", help="Run the closed-loop demonstration")
    demo.add_argument("--utterance", required=True)
    demo.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    demo.add_argument("--break-step", dest="break_step")
    demo.add_argument("--approve", action="store_true")
    demo.add_argument("--idempotency-key")
    status = sub.add_parser("status", help="Show recent runs")
    status.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    args = parser.parse_args(argv)
    if args.cmd == "demo":
        runtime = Runtime(args.ledger, fail_step=args.break_step)
        run = runtime.handle(
            Request(utterance=args.utterance, idempotency_key=args.idempotency_key),
            approved=args.approve,
        )
        print(f"run_id={run.run_id}")
        print(f"scenario={run.scenario_id}")
        print(f"status={run.status}")
        print(f"idempotency_key={run.idempotency_key}")
        if run.resumed_from:
            print(f"resumed_from={run.resumed_from}")
        for step in run.steps:
            mark = "ok" if step.ok else "FAIL"
            device = f" [{step.device}]" if step.device else ""
            print(f"  {mark} {step.step_id} ({step.product}){device}: {step.summary}")
        print(run.spoken)
        return 0 if run.status == "success" else 1
    runtime = Runtime(args.ledger)
    rows = runtime.ledger.latest()
    if not rows:
        print("no runs")
        return 0
    for run in rows:
        print(f"{run.status:8} {run.scenario_id:40} {run.utterance[:60]}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
