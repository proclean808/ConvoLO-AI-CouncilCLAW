from __future__ import annotations

import re
from convolo.models import Operation, Request

SCENARIOS: dict[str, Operation] = {
    "personal.ai.chain_review": Operation(
        scenario_id="personal.ai.chain_review", family="ai",
        title="Task to Grok Bot to review to synthesis",
        requires_beta=False, destructive=False,
        steps=("grok_bot.work", "review.critique", "grok_bot.synthesize"),
    ),
    "personal.founder.recommend": Operation(
        scenario_id="personal.founder.recommend", family="founder",
        title="Research to compare to recommendation",
        requires_beta=False, destructive=False,
        steps=("grok_bot.research", "grok_bot.compare", "review.recommendation", "grok_bot.recommend"),
    ),
    "personal.communication.draft_response": Operation(
        scenario_id="personal.communication.draft_response", family="communication",
        title="Incoming to summarize to draft",
        requires_beta=False, destructive=True,
        steps=("grok_bot.summarize", "grok_bot.draft", "owner.approve_send"),
    ),
    "personal.phone.alpha_to_beta_inject": Operation(
        scenario_id="personal.phone.alpha_to_beta_inject", family="phone",
        title="Alpha to work to Beta inject to capture to Alpha",
        requires_beta=True, destructive=False,
        steps=("grok_bot.prepare", "alpha.handoff", "beta.inject", "beta.capture", "alpha.receive"),
    ),
    "personal.build.implement_validate": Operation(
        scenario_id="personal.build.implement_validate", family="build",
        title="Inspect to implement to validate to report",
        requires_beta=False, destructive=False,
        steps=("grok_build.inspect", "grok_build.implement", "grok_build.test", "grok_build.report"),
    ),
}

_RULES = [
    (re.compile(r"\b(beta|other phone|handoff|inject|put (the )?(draft|result) on)\b", re.I), "personal.phone.alpha_to_beta_inject"),
    (re.compile(r"\b(implement|repository|grok build|repair|retest)\b", re.I), "personal.build.implement_validate"),
    (re.compile(r"\b(email|reply|draft response|meeting|calendar|message)\b", re.I), "personal.communication.draft_response"),
    (re.compile(r"\b(research|compare|recommend|options|specification)\b", re.I), "personal.founder.recommend"),
    (re.compile(r"\b(review|critique|synthesize|parallel)\b", re.I), "personal.ai.chain_review"),
]

def resolve(request: Request) -> Operation:
    text = request.utterance.strip()
    if not text:
        raise ValueError("empty request")
    for pattern, scenario_id in _RULES:
        if pattern.search(text):
            return SCENARIOS[scenario_id]
    return SCENARIOS["personal.ai.chain_review"]
