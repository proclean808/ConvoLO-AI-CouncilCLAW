from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class Service:
    key: str
    product: str
    role: str

SERVICES: dict[str, Service] = {
    "make": Service("make", "Make", "workflow fabric"),
    "grok_bot": Service("grok_bot", "Grok Bot", "bounded automated Grok work"),
    "grok_build": Service("grok_build", "Grok Build", "software-engineering worker"),
    "grok_voice": Service("grok_voice", "Grok Voice", "xAI realtime voice when selected"),
    "librechat": Service("librechat", "LibreChat", "conversational foundation/reference"),
    "osmo": Service("osmo", "OsmO", "telephone-assistant behavioral reference"),
    "voiceclaw": Service("voiceclaw", "VoiceCLAW", "controlled telephone assistant"),
    "phoneclaw": Service("phoneclaw", "PhoneCLAW", "Android device-control path"),
    "automate": Service("automate", "Automate", "Android workflow mechanism"),
    "termux": Service("termux", "Termux", "on-device shell/runtime"),
    "shizuku": Service("shizuku", "Shizuku", "Android privileged-bridge mechanism"),
    "closepaw": Service("closepaw", "ClosePaw", "existing device mechanism"),
}

def product_for_step(step_id: str) -> Service:
    if step_id.startswith("grok_build."):
        return SERVICES["grok_build"]
    if step_id.startswith("review."):
        return Service("review", "available review model", "critique / challenge")
    if step_id.startswith("grok_bot."):
        return SERVICES["grok_bot"]
    if step_id.startswith(("alpha.", "beta.")):
        return SERVICES["phoneclaw"]
    if step_id.startswith("owner."):
        return Service("convolo", "ConvoLO", "owner interface and approval")
    return SERVICES["make"]
