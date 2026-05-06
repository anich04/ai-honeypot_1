from __future__ import annotations

from dataclasses import dataclass


SUSPICIOUS_TERMS = {
    "/admin": 20,
    "wp-login": 25,
    ".env": 30,
    "cmd=": 25,
    "passwd": 30,
    "shadow": 30,
    "../": 35,
    "%2e%2e": 35,
    "select ": 25,
    "union ": 25,
    "nmap": 20,
    "masscan": 25,
}


@dataclass(frozen=True)
class EventScore:
    value: int
    reasons: list[str]


def score_event(protocol: str, summary: str, payload: dict[str, object]) -> EventScore:
    text = f"{protocol} {summary} {payload}".lower()
    value = 10
    reasons = ["baseline interaction"]

    for term, weight in SUSPICIOUS_TERMS.items():
        if term in text:
            value += weight
            reasons.append(f"matched suspicious term: {term}")

    if protocol == "tcp":
        value += 10
        reasons.append("raw tcp service probe")

    if len(str(payload)) > 2000:
        value += 10
        reasons.append("large request payload")

    return EventScore(value=min(value, 100), reasons=reasons)

