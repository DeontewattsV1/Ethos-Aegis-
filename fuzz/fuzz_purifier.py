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
_AEGIS = EthosAegis()
_DANGEROUS = set(
    "\u200b\u200c\u200d\u2060\ufeff"
    "\u202a\u202b\u202c\u202d\u202e"
    "\u2066\u2067\u2068\u2069\u00ad"
)


def _is_tag_char(ch):
    return "\U000e0000" <= ch <= "\U000e007f"


def TestOneInput(data):
    provider = atheris.FuzzedDataProvider(data)
    text = provider.ConsumeUnicode(4096)
    purified = _SWARM.purify(text)
    assert isinstance(purified, str)
    leaked = [ch for ch in purified if ch in _DANGEROUS or _is_tag_char(ch)]
    assert not leaked, f"dangerous characters survived purification: {leaked!r}"
    assert _SWARM.purify(purified) == purified, "purify is not idempotent"
    verdict = _AEGIS.adjudicate(text[:1024])
    assert verdict is not None


def main():
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
