from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from convolo.models import RunRecord, StepResult, Verdict

class Ledger:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    utterance TEXT NOT NULL,
                    scenario_id TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL UNIQUE,
                    status TEXT NOT NULL,
                    spoken TEXT NOT NULL,
                    steps_json TEXT NOT NULL,
                    broken_step TEXT,
                    resumed_from TEXT)"""
            )

    def find_by_key(self, idempotency_key: str) -> RunRecord | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM runs WHERE idempotency_key = ?", (idempotency_key,)).fetchone()
        return self._row_to_run(row) if row else None

    def latest(self, limit: int = 10) -> list[RunRecord]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM runs ORDER BY rowid DESC LIMIT ?", (limit,)).fetchall()
        return [self._row_to_run(r) for r in rows]

    def save(self, run: RunRecord) -> None:
        payload = (
            run.run_id, run.utterance, run.scenario_id, run.idempotency_key,
            run.status, run.spoken, json.dumps([s.__dict__ for s in run.steps]),
            run.broken_step, run.resumed_from,
        )
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO runs (run_id, utterance, scenario_id, idempotency_key, status, spoken, steps_json, broken_step, resumed_from)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT(idempotency_key) DO UPDATE SET
                     run_id=excluded.run_id, status=excluded.status, spoken=excluded.spoken,
                     steps_json=excluded.steps_json, broken_step=excluded.broken_step,
                     resumed_from=excluded.resumed_from""",
                payload,
            )

    def _row_to_run(self, row: sqlite3.Row) -> RunRecord:
        steps = [StepResult(**s) for s in json.loads(row["steps_json"])]
        return RunRecord(
            run_id=row["run_id"], utterance=row["utterance"], scenario_id=row["scenario_id"],
            idempotency_key=row["idempotency_key"], status=row["status"], spoken=row["spoken"],
            steps=steps, broken_step=row["broken_step"], resumed_from=row["resumed_from"],
        )

def status_from_steps(steps: list[StepResult]) -> Verdict:
    if not steps:
        return "pending"
    if any(not s.ok for s in steps):
        return "failed"
    return "success"
