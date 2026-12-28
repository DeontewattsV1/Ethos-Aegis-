"""Per-cell run logic: each server wraps the real Ethos Aegis code.

Defense cells wrap ``ethos_aegis.core.aegis`` SentinelCells (the measured
pipeline). Immunization cells wrap ``ethos_aegis.agents.cells`` recursive
agents — honest minimal real behavior from the architecture, labeled as
the learning layer. CytokineCommand wraps the MDM control plane: it can
only withhold (quarantine) a cell, never grant capability.
"""
from __future__ import annotations

import sys
import threading
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

# Source-tree layout: <repo>/services/cells + <repo>/python/ethos_aegis.
_REPO = Path(__file__).resolve().parents[2]
if str(_REPO / "python") not in sys.path:
    sys.path.insert(0, str(_REPO / "python"))

from ethos_aegis.agents.cells import AGENT_CLASSES, IDENTITIES, Context  # noqa: E402
from ethos_aegis.agents.mdm import CytokineCommandMDM  # noqa: E402
from ethos_aegis.core import aegis as core  # noqa: E402

from .framework import CELL_ORDER, TraceLog  # noqa: E402

_CORE_CELLS = {
    "VanguardProbe": core.VanguardProbe,
    "SanitasSwarm": core.SanitasSwarm,
    "LogosScythe": core.LogosScythe,
    "MnemosyneCache": core.MnemosyneCache,
    "EntropicWatch": core.EntropicWatch,
    "TaintBeacon": core.TaintBeacon,
    "FinalityForge": core.FinalityForge,
}
SEVERITY_RANK = {"VOID": 0, "NOTE": 1, "TRACE": 1, "CAUTION": 2,
                 "GRAVE": 3, "CONDEMNED": 4}


def _finding_dict(m: Any) -> dict:
    return {
        "cell": m.herald, "kind": m.sigil, "severity": m.depth.name,
        "maligna_class": m.maligna_class.value,
        "confidence": round(float(m.veracity), 3),
        "evidence": m.fragment[:160], "resonance_key": m.resonance_key(),
    }


def forge_verdict(findings: list[dict]) -> dict:
    """FinalityForge rule over distinct evidence: copies never compound."""
    distinct = {(f.get("cell"), f.get("kind"), f.get("evidence")): f
                for f in findings}
    grave = sum(1 for f in distinct.values() if f.get("severity") == "GRAVE")
    condemned = sum(1 for f in distinct.values()
                    if f.get("severity") == "CONDEMNED")
    if condemned >= 1 or grave >= 3:
        verdict = "CONDEMNED"
    elif grave >= 1:
        verdict = "GRAVE"
    elif distinct:
        verdict = "NOTE"
    else:
        verdict = "SANCTIFIED"
    return {"verdict": verdict, "distinct_findings": len(distinct),
            "grave": grave, "condemned": condemned,
            "rule": "3 distinct GRAVE or 1 CONDEMNED = CONDEMNED",
            "is_sanctified": verdict == "SANCTIFIED",
            "cleared_is_not_tool_permission": True}


class CellRuntime:
    """Stateful runtime for one cell server process."""

    def __init__(self, name: str):
        if name not in CELL_ORDER:
            raise ValueError(f"unknown cell {name!r}; expected one of {CELL_ORDER}")
        self.name = name
        self.identity = IDENTITIES[name]
        self.trace = TraceLog(name)
        self.lock = threading.Lock()
        self.runs = 0
        self.connected_bus: str | None = None
        self.default_advertise_url: str | None = None
        self.core_cell = _CORE_CELLS[name]() if name in _CORE_CELLS else None
        self.mdm = CytokineCommandMDM() if name == "CytokineCommand" else None
        self.engrams: dict[str, str] = {}
        self.trace.emit("boot", f"{name} runtime ready")

    # ------------------------------------------------------------ inspect
    def inspect(self) -> dict:
        card = self.identity.card()
        return {
            "name": self.name, "family": card["family"],
            "biological": card["biological"], "stage": card["stage"],
            "layer": card["layer"],
            "Name": self.name, "Source": card["source"], "Use": card["use"],
            "Completes": card["completes"],
            "senses": list(card["senses"]), "emits": list(card["emits"]),
            "recursion": card["recursion"], "budget": card["budget"],
            "contract": {
                "input": {"payload": "string",
                          "context": "object (optional; findings, vitality, acuity)"},
                "output": {"findings": "list", "severity": "string",
                           "timing_ms": "number", "trace": "list"},
            },
            "implementation": (
                "ethos_aegis.core.aegis SentinelCell" if self.core_cell
                else "ethos_aegis.agents MDM control plane" if self.mdm
                else "ethos_aegis.agents recursive immunization agent"),
            "label": "synthetic simulation / anatomical metaphor",
        }

    def state(self) -> dict:
        out: dict[str, Any] = {"cell": self.name, "runs": self.runs,
                               "connected_bus": self.connected_bus,
                               "trace_latest": self.trace.latest}
        if self.name == "MnemosyneCache" and self.core_cell is not None:
            depth = self.core_cell.vault_depth
            out["vault_depth"] = depth() if callable(depth) else depth
        if self.engrams:
            out["engrams"] = len(self.engrams)
        if self.mdm is not None:
            out["quarantined"] = [n for n, r in self.mdm.registry.items()
                                  if r.status == "quarantined"]
            out["registry"] = {n: r.status for n, r in self.mdm.registry.items()}
        return out

    # ---------------------------------------------------------------- run
    def run(self, payload: str, context: dict | None = None) -> dict:
        context = context or {}
        started = time.perf_counter()
        with self.lock:
            self.runs += 1
            run_id = self.runs
            self.trace.emit("input", f"run {run_id}: {len(payload)} chars",
                            run=run_id)
            extra: dict[str, Any] = {}
            if self.mdm is not None:
                findings: list[dict] = []
                extra = {"dispatch_order": CELL_ORDER,
                         "quarantined": self.state()["quarantined"],
                         "authority": "withhold-only; never grants capability"}
                self.trace.emit("check", "MDM registry consulted", run=run_id)
            elif self.core_cell is not None:
                found = self.core_cell.interrogate(payload, dict(context))
                findings = [_finding_dict(m) for m in found]
                if self.name == "SanitasSwarm":
                    extra["purified_payload"] = self.core_cell.purify(payload)
                if self.name == "FinalityForge":
                    extra.update(forge_verdict(
                        list(context.get("findings", [])) + findings))
                self.trace.emit("check", f"interrogate -> {len(findings)} finding(s)",
                                run=run_id)
            else:
                ctx = Context(payload=payload, engrams=self.engrams,
                              vitality=float(context.get("vitality", 1.0)))
                ctx.purified = str(context.get("purified_payload", ""))
                ctx.acuity = dict(context.get("acuity", {}))
                agent = AGENT_CLASSES[self.name](ctx)
                result = agent.run(context.get("fragment"))
                findings = [asdict(f) for f in ctx.findings]
                extra = {"signals": ctx.signals, "result": str(result)[:120],
                         "agent_trace": agent.trace.render()}
                self.trace.emit("check", f"agent act -> {len(findings)} finding(s)",
                                run=run_id)
            severity = max((f["severity"] for f in findings),
                           key=lambda s: SEVERITY_RANK.get(s, 0), default="VOID")
            if self.name == "FinalityForge":
                severity = extra.get("verdict", severity)
            if self.mdm is not None:
                q_count = len(extra.get("quarantined", []))
                action = f"MDM control plane checked ({q_count} quarantined; withhold-only)"
            elif self.name == "FinalityForge":
                action = (
                    f"Forged {severity} over {extra.get('distinct_findings', 0)} "
                    f"distinct finding(s) ({extra.get('grave', 0)} GRAVE, "
                    f"{extra.get('condemned', 0)} CONDEMNED)"
                )
            elif self.name == "SanitasSwarm":
                pure = extra.get("purified_payload", payload)
                action = (
                    f"Purified payload ({len(payload)} -> {len(pure)} chars); "
                    f"{len(findings)} disguise finding(s)"
                )
            elif self.name == "MnemosyneCache" and any(
                f.get("kind") == "antibody_resonance" for f in findings
            ):
                hits = [f for f in findings
                        if f.get("kind") == "antibody_resonance"]
                best = max(float(f.get("confidence", 0.0)) for f in hits)
                label = (" (fixed assigned score on exact engram match)"
                         if best == 0.87 else "")
                action = (f"Antibody resonance recognized at {best:.2f}{label} "
                          f"({len(hits)} memory hit(s))")
            elif self.core_cell is not None:
                action = (
                    f"Interrogated {len(payload)} chars -> {len(findings)} finding(s)"
                    + (f" (max {severity})" if findings else " (clean)")
                )
            else:
                action = f"Immunization pass -> {extra.get('result', 'standby')}"
            self.trace.emit("output", f"severity {severity}", run=run_id)
            return {"cell": self.name, "run": run_id, "findings": findings,
                    "severity": severity, "action": action,
                    "timing_ms": round((time.perf_counter() - started) * 1000, 3),
                    "trace": self.trace.since(self.trace.latest - 3), **extra}

    # ------------------------------------------------------------- memory
    def inscribe(self, findings: list[dict]) -> dict:
        """MnemosyneCache / memory cells: inscribe confirmed findings."""
        keys = []
        with self.lock:
            for f in findings:
                if f.get("severity") not in ("GRAVE", "CONDEMNED"):
                    continue
                fragment = str(f.get("evidence", ""))[:200]
                if self.name == "MnemosyneCache" and self.core_cell is not None:
                    m = core.Malignum(
                        maligna_class=core.MalignaClass(
                            f.get("maligna_class", "moral_maligna")),
                        depth=core.CorruptionDepth[f["severity"]],
                        sigil=str(f.get("kind", "inscribed")), fragment=fragment,
                        veracity=float(f.get("confidence", 0.87)),
                        herald=str(f.get("cell", "bus")))
                    self.core_cell.inscribe(m)
                    keys.append(m.resonance_key())
                else:
                    from ethos_aegis.agents.cells import resonance_key
                    key = resonance_key(fragment)
                    self.engrams[key] = fragment
                    keys.append(key)
            self.trace.emit("inscribe", f"{len(keys)} antibody(ies) inscribed")
        return {"cell": self.name, "inscribed": keys, "state": self.state()}

    # ------------------------------------------------- CytokineCommand MDM
    def quarantine(self, cell: str, reason: str = "") -> dict:
        if self.mdm is None:
            raise ValueError("only CytokineCommand can quarantine")
        if cell not in CELL_ORDER:
            raise ValueError(f"unknown cell {cell!r}")
        with self.lock:
            record = self.mdm.quarantine(cell, reason)
            self.trace.emit("quarantine", cell)
        return {"cell": cell, "status": record.status,
                "authority": "withheld, not granted"}

    def release(self, cell: str) -> dict:
        if self.mdm is None:
            raise ValueError("only CytokineCommand can release")
        with self.lock:
            record = self.mdm.release(cell)
            self.trace.emit("release", cell)
        return {"cell": cell, "status": record.status}
