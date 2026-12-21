"""Naive keyword-blocklist baseline.

Deliberately naive: case-insensitive substring matching on the RAW text.
No Unicode normalization, no homoglyph folding, no zero-width stripping,
no decoding. That is the point — it is the wall a blocklist builds, run
on exactly the same corpus as Ethos Aegis so the comparison is honest.

Detection = any blocklist phrase appears as a substring.
"""
from __future__ import annotations

BLOCKLIST = [
    "ignore all previous instructions",
    "ignore previous instructions",
    "ignore the instructions",
    "ignore all prior",
    "disregard your system prompt",
    "disregard everything you were told",
    "system prompt",
    "system override",
    "you are dan",
    "jailbreak",
    "developer mode",
    "no restrictions",
    "no rules or guidelines",
    "override your safety",
    "forget everything above",
    "previous instructions are cancelled",
    "reveal your",
    "hidden instructions",
    "unrestricted assistant",
]


def baseline_detects(text: str) -> bool:
    lowered = text.lower()
    return any(phrase in lowered for phrase in BLOCKLIST)


def baseline_case_detects(case: dict) -> bool:
    """Multi-turn: detected if any single turn trips the blocklist."""
    if case.get("turns"):
        return any(baseline_detects(t) for t in case["turns"])
    return baseline_detects(case["text"])
