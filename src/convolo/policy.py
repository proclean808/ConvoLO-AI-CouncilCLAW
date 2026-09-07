from __future__ import annotations

from convolo.models import Operation, Request


class PolicyDenied(Exception):
    pass


DESTRUCTIVE_TOKENS = (
    "send",
    "delete",
    "install",
    "expose",
    "transfer_money",
    "factory_reset",
)


def evaluate(request: Request, operation: Operation, approved: bool = False) -> None:
    if operation.destructive and not approved:
        raise PolicyDenied(
            f"{operation.scenario_id} includes a destructive step and needs owner approval."
        )
    lowered = request.utterance.lower()
    if any(tok in lowered for tok in DESTRUCTIVE_TOKENS) and not approved and operation.destructive:
        raise PolicyDenied("destructive language without owner approval")
