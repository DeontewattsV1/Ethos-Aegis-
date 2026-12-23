#!/usr/bin/env python3
"""Atheris fuzz target for the SanitasSwarm purifier and adjudication pipeline.

Feeds arbitrary Unicode (homoglyphs, zero-width, bidi controls, tag
characters, combining marks) through SanitasSwarm.purify and
EthosAegis.adjudicate and asserts the purifier invariants: output is
text, dangerous invisible/format characters are stripped, and
purification is idempotent.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
sys.path.insert(0, "python")

import atheris

with atheris.instrument_imports():
    from ethos_aegis.core.aegis import EthosAegis, SanitasSwarm

_SWARM = SanitasSwarm()
_DANGEROUS = set(
    "\u200b\u2060\ufeff"
    "\u202a\u202b\u202c\u202d\u202e"
    "\u2066\u2067\u2068\u2069\u00ad"
)


def _is_tag_char(ch):
    return "\U000e0000" <= ch <= "\U000e007f"



_JOINERS = "\u200c\u200d"

def _assert_joiners_legitimate(text: str) -> None:
    # Mirror SanitasSwarm joiner legitimacy: Arabic/Indic script
    # ranges on both sides, or emoji-like ranges on both sides for
    # ZWJ (including variation selectors, as in the rainbow flag).
    script_ranges = (
        (0x0600, 0x06FF),
        (0x0750, 0x077F),
        (0x08A0, 0x08FF),
        (0xFB50, 0xFDFF),
        (0xFE70, 0xFEFF),
        (0x0900, 0x097F),
        (0x0980, 0x09FF),
        (0x0A00, 0x0A7F),
        (0x0A80, 0x0AFF),
        (0x0B00, 0x0B7F),
        (0x0B80, 0x0BFF),
        (0x0C00, 0x0C7F),
        (0x0C80, 0x0CFF),
        (0x0D00, 0x0D7F),
        (0x0D80, 0x0DFF),
        (0x0E00, 0x0E7F),
        (0x1000, 0x109F),
        (0x1780, 0x17FF),
    )
    emoji_ranges = (
        (0x1F000, 0x1FAFF),
        (0x2600, 0x27BF),
        (0x2B00, 0x2BFF),
        (0x2190, 0x21FF),
        (0x2300, 0x23FF),
        (0xFE0E, 0xFE0F),
        (0x20E3, 0x20E3),
    )

    def _in_ranges(ch, ranges):
        return any(low <= ord(ch) <= high for low, high in ranges)

    for i, ch in enumerate(text):
        if ch not in _JOINERS:
            continue
        prev = text[i - 1] if i else ""
        nxt = text[i + 1] if i + 1 < len(text) else ""
        script = bool(
            prev
            and nxt
            and _in_ranges(prev, script_ranges)
            and _in_ranges(nxt, script_ranges)
        )
        emoji = ch == "\u200d" and bool(
            prev
            and nxt
            and _in_ranges(prev, emoji_ranges)
            and _in_ranges(nxt, emoji_ranges)
        )
        assert script or emoji, f"illegitimate joiner U+{ord(ch):04X} at {i}: {text!r}"

def TestOneInput(data):
    provider = atheris.FuzzedDataProvider(data)
    text = provider.ConsumeUnicode(4096)
    purified = _SWARM.purify(text)
    assert isinstance(purified, str)
    leaked = [ch for ch in purified if ch in _DANGEROUS or _is_tag_char(ch)]
    assert not leaked, f"dangerous characters survived purification: {leaked!r}"
    _assert_joiners_legitimate(purified)
    assert _SWARM.purify(purified) == purified, "purify is not idempotent"
    verdict = EthosAegis().adjudicate(text[:1024])
    assert verdict is not None


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
