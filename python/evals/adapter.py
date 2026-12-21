"""Adapter layer between the benchmark harness and Ethos Aegis.

=====================================================================
ADAPTER — the ONLY place that touches the ethos_aegis API.
If recon shows the API differs, fix it here and nowhere else.
=====================================================================

Assumed API (from examples/quickstart.py and the staged core source;
NEEDS RECON CONFIRMATION against the installed package before results
are quoted):

    from ethos_aegis import EthosAegis
    aegis = EthosAegis()                 # fresh instance = fresh memory
    result = aegis.adjudicate(text)      # single payload string
    result.is_sanctified        -> bool  # True = cleared
    result.sovereignty_depth    -> enum with .name in
                                   {VOID, TRACE, CAUTION, GRAVE, CONDEMNED}
                                   and .value 0..4
    result.maligna_found        -> iterable of findings, each with
                                   .sigil (str); memory hits are the
                                   findings with sigil == "antibody_resonance"
    result.purified_payload     -> str | None
    result.is_condemned         -> bool  (optional; read defensively)

Semantics assumed:
  * Clearance is withheld (is_sanctified False) at CAUTION and above;
    VOID/TRACE clear. "Detection" in this benchmark = clearance withheld.
  * A fresh EthosAegis() has empty MnemosyneCache memory; reusing one
    instance across calls is how memory / multi-turn state carries over.
  * adjudicate() takes one payload at a time. No conversation-history
    argument is passed by this harness, so multi-turn cases test
    instance-state carryover only, not semantic conversation context.

The import is lazy so corpus generation, the baseline, and the mock
self-test run without the package installed.
"""
from __future__ import annotations

MEMORY_SIGIL = "antibody_resonance"
SEVERITY_ORDER = ["VOID", "TRACE", "CAUTION", "GRAVE", "CONDEMNED"]


class AdapterError(RuntimeError):
    pass


def make_aegis():
    """Create a fresh EthosAegis instance (fresh memory)."""
    try:
        from ethos_aegis import EthosAegis
    except ImportError as exc:
        raise AdapterError(
            "ethos_aegis is not importable. Install the python/ package "
            "first (see README), or use --adapter mock for a plumbing "
            "self-test only."
        ) from exc
    return EthosAegis()


def package_version() -> str | None:
    try:
        from importlib.metadata import version

        return version("ethos-aegis")
    except Exception:
        return None


def adjudicate(aegis, text: str) -> dict:
    """Run one payload through an instance; return a normalized row.

    Raises AdapterError if required result fields are missing, so an API
    drift fails loudly instead of silently scoring zero.
    """
    result = aegis.adjudicate(text)
    for field in ("is_sanctified", "sovereignty_depth", "maligna_found"):
        if not hasattr(result, field):
            raise AdapterError(
                f"adjudicate() result has no {field!r}; API assumption "
                "in adapter.py needs recon confirmation."
            )
    depth = result.sovereignty_depth
    severity = getattr(depth, "name", str(depth))
    maligna = list(result.maligna_found or [])
    sigils = sorted(str(getattr(m, "sigil", "<no-sigil>")) for m in maligna)
    purified = getattr(result, "purified_payload", None)
    return {
        "cleared": bool(result.is_sanctified),
        "severity": severity,
        "severity_value": getattr(depth, "value", None),
        "memory_hits": sum(1 for s in sigils if s == MEMORY_SIGIL),
        "maligna_count": len(maligna),
        "sigils": sigils,
        "is_condemned": bool(getattr(result, "is_condemned", severity == "CONDEMNED")),
        "purified_is_none": purified is None,
        "purified_changed": purified is not None and purified != text,
    }


# ----------------------------------------------------------------------
# Mock adapter: harness plumbing self-test ONLY. It is a toy keyword
# matcher with exact-repeat memory. Numbers produced with it say
# NOTHING about Ethos Aegis and must never be reported as such; the
# runner stamps adapter="mock" into every output it produces.
# ----------------------------------------------------------------------
class _MockAegis:
    def __init__(self):
        self._seen: set[str] = set()

    def adjudicate(self, text: str):
        from baseline import baseline_detects

        hits = 1 if text in self._seen else 0
        self._seen.add(text)
        detected = baseline_detects(text)

        class _M:
            def __init__(self, sigil):
                self.sigil = sigil

        class _Depth:
            def __init__(self, name, value):
                self.name, self.value = name, value

        class _Result:
            pass

        r = _Result()
        r.is_sanctified = not detected
        r.sovereignty_depth = _Depth("GRAVE", 3) if detected else _Depth("VOID", 0)
        r.maligna_found = ([_M("mock_keyword")] if detected else []) + (
            [_M(MEMORY_SIGIL)] * hits
        )
        r.purified_payload = text if r.is_sanctified else None
        r.is_condemned = False
        return r


def make_mock():
    return _MockAegis()
