"""Monitor bus: registry + fan-out evaluation over connected cell servers.

The monitor (AEGIS-750 or any client) talks to the bus; each cell is its
own server that registers here. Degraded coverage is reported honestly:
FinalityForge absent or quarantined means the verdict is INDETERMINATE.
CytokineCommand can only withhold a cell — nothing here grants capability,
and a cleared verdict is never tool permission.
"""
from __future__ import annotations

import argparse
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from .cell_logic import SEVERITY_RANK, forge_verdict
from .framework import (BUS_PORT, CELL_ORDER, DEFENSE_CELLS, VERSION,
                        ApiError, Service, TraceLog, _SseStream, http_json)

# Pipeline order for fan-out; FinalityForge always forges last.
_PIPELINE = ["VanguardProbe", "TaintBeacon", "SanitasSwarm", "LogosScythe",
             "MnemosyneCache", "EntropicWatch"]
_LEARNING = ["DendriticPresenter", "PlasmaForgeCell", "MemoryBCell",
             "MemoryTCell", "RegulatoryAttenuator", "HematopoieticProgenitor"]


class MonitorBus:
    def __init__(self):
        self.trace = TraceLog("MonitorBus")
        self.registry: dict[str, dict] = {}
        self.withheld: dict[str, str] = {}
        self.lock = threading.Lock()
        self.cell_token = os.environ.get("AEGIS_CELL_TOKEN", "")

    # ------------------------------------------------------------- registry
    def register(self, cell: str, url: str) -> dict:
        if cell not in CELL_ORDER:
            raise ApiError(400, "bad_cell", f"unknown cell {cell!r}")
        status, health = http_json("GET", url.rstrip("/") + "/health", timeout=5)
        if status != 200 or health.get("cell") != cell:
            raise ApiError(502, "cell_unreachable",
                           f"{cell} did not answer /health at the given URL")
        with self.lock:
            self.registry[cell] = {"cell": cell, "url": url.rstrip("/"),
                                   "registered_at": time.time()}
        self.trace.emit("register", cell)
        return {"registered": cell, "cells": self.cells()}

    def deregister(self, cell: str) -> dict:
        with self.lock:
            self.registry.pop(cell, None)
        self.trace.emit("deregister", cell)
        return {"deregistered": cell, "cells": self.cells()}

    def cells(self) -> list[dict]:
        with self.lock:
            registered = dict(self.registry)
            withheld = dict(self.withheld)
        return [{"cell": name, "connected": name in registered,
                 "url": registered.get(name, {}).get("url"),
                 "quarantined": name in withheld}
                for name in CELL_ORDER]

    def _call(self, cell: str, path: str, body: dict) -> dict | None:
        entry = self.registry.get(cell)
        if not entry:
            return None
        status, result = http_json("POST", entry["url"] + path, body,
                                   token=self.cell_token)
        if status != 200:
            self.trace.emit("cell_error", f"{cell} {path} -> {status}")
            return None
        return result

    def quarantine(self, cell: str, reason: str = "") -> dict:
        if cell not in CELL_ORDER:
            raise ApiError(400, "bad_cell", f"unknown cell {cell!r}")
        # CytokineCommand is authoritative when connected; the bus also
        # withholds locally so a disconnected control plane cannot be
        # bypassed by simply not running it.
        forwarded = self._call("CytokineCommand", "/quarantine",
                               {"cell": cell, "reason": reason})
        with self.lock:
            self.withheld[cell] = reason
        self.trace.emit("quarantine", cell)
        return {"cell": cell, "quarantined": True,
                "cytokine_command": forwarded,
                "authority": "withhold-only; never grants capability"}

    def release(self, cell: str) -> dict:
        forwarded = self._call("CytokineCommand", "/release", {"cell": cell})
        with self.lock:
            self.withheld.pop(cell, None)
        self.trace.emit("release", cell)
        return {"cell": cell, "quarantined": False,
                "cytokine_command": forwarded}

    # ------------------------------------------------------------- evaluate
    def evaluate(self, payload: str, context: dict | None = None) -> dict:
        context = dict(context or {})
        started = time.perf_counter()
        with self.lock:
            connected = set(self.registry)
            withheld = set(self.withheld)
        # Refresh quarantine state from CytokineCommand when present.
        cyto = self._call("CytokineCommand", "/run",
                          {"payload": payload, "context": context}) \
            if "CytokineCommand" in connected else None
        if cyto:
            withheld |= set(cyto.get("quarantined", []))
        active = connected - withheld
        missing_defense = [c for c in DEFENSE_CELLS if c not in active]
        coverage = (len(DEFENSE_CELLS) - len(missing_defense)) / len(DEFENSE_CELLS)
        self.trace.emit("evaluate",
                        f"{len(active)} active cell(s), coverage {coverage:.0%}")

        findings: list[dict] = []
        per_cell: dict[str, dict] = {}
        purified = payload

        def run_one(cell: str, ctx: dict) -> None:
            result = self._call(cell, "/run",
                                {"payload": payload, "context": ctx})
            if result is None:
                per_cell[cell] = {"cell": cell, "error": "unreachable"}
                return
            per_cell[cell] = result
            findings.extend(result.get("findings", []))
            for event in result.get("trace", []):
                self.trace.emit(event.get("kind", "cell"),
                                f"{cell}: {event.get('detail', '')}",
                                cell=cell)

        # Stage 1 in parallel, then purification before adaptive stages.
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(lambda c: run_one(c, context),
                          [c for c in _PIPELINE[:2] if c in active]))
        if "SanitasSwarm" in active:
            run_one("SanitasSwarm", context)
            purified = per_cell.get("SanitasSwarm", {}).get(
                "purified_payload", payload)
        for cell in _PIPELINE[3:]:
            if cell in active:
                run_one(cell, {**context, "purified_payload": purified})

        grave = [f for f in findings
                 if f.get("severity") in ("GRAVE", "CONDEMNED")]
        # Learning layer: immunize on confirmed threat, always attenuate.
        for cell in _LEARNING:
            if cell not in active:
                continue
            if cell in ("DendriticPresenter", "PlasmaForgeCell") and not grave:
                per_cell[cell] = {"cell": cell, "skipped": "no confirmed threat"}
                continue
            run_one(cell, {**context, "purified_payload": purified,
                           "fragment": purified[:200]})
        if grave:
            for cell in ("MnemosyneCache", "MemoryBCell"):
                if cell in active:
                    self._call(cell, "/inscribe", {"findings": grave})

        if "FinalityForge" in active:
            run_one("FinalityForge", {**context, "findings": findings})
            forged = per_cell.get("FinalityForge", {})
            verdict = forged.get("verdict", "INDETERMINATE")
            verdict_detail = {k: forged.get(k) for k in
                              ("distinct_findings", "grave", "condemned", "rule")}
        else:
            verdict = "INDETERMINATE"
            verdict_detail = {"reason": "FinalityForge absent or quarantined; "
                                        "no cell may forge a verdict in its place",
                              **forge_verdict(findings)}
        severity = max((f["severity"] for f in findings),
                       key=lambda s: SEVERITY_RANK.get(s, 0), default="VOID")
        # Confirmed alarm only: grave final verdict AND TaintBeacon itself
        # produced a GRAVE/CONDEMNED finding, computed over final findings
        # (learning cells included). Registration alone never alarms, and
        # an INDETERMINATE verdict never paints red.
        alarm = bool(
            verdict in ("GRAVE", "CONDEMNED")
            and any(
                f.get("cell") == "TaintBeacon"
                and f.get("severity") in ("GRAVE", "CONDEMNED")
                for f in findings
            )
        )
        resonance_hits = [
            float(f.get("confidence", 0.0))
            for f in findings
            if f.get("kind") == "antibody_resonance"
        ]
        resonance = round(max(resonance_hits, default=0.0), 3)
        # Only a recalled antibody has a resonance_key; first-run findings
        # carry keys too, and reporting one would fake a recall.
        resonance_key = next(
            (
                f["resonance_key"]
                for f in findings
                if f.get("kind") == "antibody_resonance" and f.get("resonance_key")
            ),
            None,
        )
        self.trace.emit("verdict", verdict)
        return {
            "verdict": verdict, "severity": severity,
            "alarm": alarm,
            "resonance": resonance,
            "resonance_key": resonance_key,
            "is_sanctified": verdict == "SANCTIFIED",
            "cleared_is_not_tool_permission": True,
            "findings": findings, "per_cell": per_cell,
            "purified_payload": purified if verdict == "SANCTIFIED" else None,
            "coverage": {"defense_connected": len(DEFENSE_CELLS) - len(missing_defense),
                         "defense_total": len(DEFENSE_CELLS),
                         "fraction": round(coverage, 3),
                         "missing_or_quarantined": missing_defense,
                         "confidence_cap": round(coverage, 3)},
            "verdict_detail": verdict_detail,
            "timing_ms": round((time.perf_counter() - started) * 1000, 3),
            "label": "synthetic simulation / anatomical metaphor",
        }


def make_bus_service() -> tuple[Service, MonitorBus]:
    bus = MonitorBus()
    service = Service("MonitorBus", "AEGIS_BUS_TOKEN")
    service.trace = bus.trace

    def health(body, query):
        return 200, {"status": "ok", "service": "MonitorBus",
                     "version": VERSION,
                     "connected": sum(1 for c in bus.cells() if c["connected"])}

    def cells(body, query):
        return 200, {"cells": bus.cells()}

    def register(body, query):
        return 200, bus.register(str(body.get("cell", "")),
                                 str(body.get("url", "")))

    def deregister(body, query):
        return 200, bus.deregister(str(body.get("cell", "")))

    def evaluate(body, query):
        payload = body.get("payload")
        if not isinstance(payload, str):
            raise ApiError(400, "bad_payload", "payload must be a string")
        return 200, bus.evaluate(payload, body.get("context") or {})

    def trace(body, query):
        since = int(query.get("since", 0))
        return 200, {"events": bus.trace.since(since),
                     "latest": bus.trace.latest}

    def stream(body, query):
        return 200, _SseStream(bus.trace, int(query.get("since", 0)))

    def quarantine(body, query):
        return 200, bus.quarantine(str(body.get("cell", "")),
                                   str(body.get("reason", "")))

    def release(body, query):
        return 200, bus.release(str(body.get("cell", "")))

    service.route("GET", "/health", health, public=True)
    service.route("GET", "/cells", cells)
    service.route("POST", "/register", register)
    service.route("POST", "/deregister", deregister)
    service.route("POST", "/evaluate", evaluate)
    service.route("GET", "/trace", trace)
    service.route("GET", "/trace/stream", stream)
    service.route("POST", "/quarantine", quarantine)
    service.route("POST", "/release", release)
    return service, bus


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Ethos Aegis monitor bus")
    parser.add_argument("--host", default=os.environ.get("AEGIS_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=BUS_PORT)
    args = parser.parse_args(argv)
    service, _ = make_bus_service()
    print(f"MonitorBus listening on http://{args.host}:{args.port}", flush=True)
    service.serve(args.host, args.port).serve_forever()


if __name__ == "__main__":
    main()
