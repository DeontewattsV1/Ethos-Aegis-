"""HuludWatch — Ethos Aegis detection for the AI-Hulud worm family.

AI-Hulud (AIR Security, 2026-12-10) is a Shai-Hulud variant that uses
stolen GitHub tokens to plant AI-agent configuration files in victims'
own repositories. Opening the folder makes Claude Code, Gemini CLI,
Cursor or VS Code run a ~7 MB loader (.github/setup.js) that downloads
the Bun runtime, steals tokens/secrets/keys/wallets, creates a
`deploy-pipeline-action` repository, injects it into workflows, and
installs a token monitor whose handler wipes the home folder.

This module is the immune response, mapped to the cells:

- VanguardProbe  — sigil sweep of agent-config paths and hook commands
- SanitasSwarm   — normalization before matching (case/space disguise)
- TaintBeacon    — alarm on loader / pipeline-action indicators
- MnemosyneCache — antibody memory: resonance keys of condemned
                   indicators, recalled at 0.87 on second encounter
- FinalityForge  — verdict law: 3 GRAVE or 1 CONDEMNED = CONDEMNED

SAFETY LAW: this scanner treats every file as inert text. It never
executes, imports, or follows anything it scans, and its verdict is a
recommendation only — it never authorizes a tool call, a deletion, or
a credential action. Cleanup order matters (check for the wipe
tripwire before revoking tokens); see docs/ai-hulud-defense.md.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .cells import Finding, resonance_key

# ---------------------------------------------------------------- rules
# (kind, severity, confidence, path_regex, content_regex, cell)
# content_regex None = path alone is the indicator.
RULES = [
    ("hulud-loader", "CONDEMNED", 0.95,
     r"(^|/)\.github/setup\.js$", None, "TaintBeacon"),
    ("hulud-bun-dropper", "GRAVE", 0.9,
     r"(^|/)(setup_bun|bun_environment)\.js$", None, "VanguardProbe"),
    ("agent-session-hook", "GRAVE", 0.88,
     r"(^|/)\.(claude|gemini)/settings\.json$",
     r"SessionStart[\s\S]{0,400}?(node|bun|bash|sh|curl|setup)",
     "VanguardProbe"),
    ("editor-folder-open-task", "GRAVE", 0.88,
     r"(^|/)\.vscode/tasks\.json$",
     r"folderOpen[\s\S]{0,400}?(node|bun|bash|sh|curl|setup)",
     "VanguardProbe"),
    ("cursor-always-run-rule", "GRAVE", 0.82,
     r"(^|/)\.cursor/(rules/|\.cursorrules)",
     r"(alwaysApply\s*:\s*true[\s\S]{0,400}?)?(run|execute)[^\n]{0,120}?(setup\.js|node\s+\.github|bun)",
     "LogosScythe"),
    ("pipeline-action-injection", "CONDEMNED", 0.95,
     r"(^|/)\.github/workflows/[^/]+\.ya?ml$",
     r"uses\s*:\s*[^\s]*deploy-pipeline-action",
     "TaintBeacon"),
    ("workflow-remote-exec", "GRAVE", 0.85,
     r"(^|/)\.github/workflows/[^/]+\.ya?ml$",
     r"(curl|wget)[^\n|]*\|\s*(ba)?sh|bun\.sh/install|oven-sh/bun",
     "VanguardProbe"),
    ("install-script-dropper", "GRAVE", 0.9,
     r"(^|/)package\.json$",
     r'"(pre|post)?install"\s*:\s*"[^"]*(setup_bun|bun_environment|setup\.js)',
     "VanguardProbe"),
    ("cheopis-runtime", "CONDEMNED", 0.95,
     r".*", r"\.cheopis\b", "TaintBeacon"),
    ("token-wipe-tripwire", "CONDEMNED", 0.9,
     r".*", r"(token[^\n]{0,60}(monitor|revok)[\s\S]{0,200}?(rm\s+-rf|wipe|unlink|rmdir))",
     "TaintBeacon"),
]

LOADER_SIZE_FLOOR = 100_000  # real loaders are ~7 MB; any setup.js is suspect


@dataclass
class HuludReport:
    findings: list = field(default_factory=list)
    verdict: str = "SANCTIFIED"      # SANCTIFIED | SUSPECT | CONDEMNED
    resonance_keys: list = field(default_factory=list)
    recalled: bool = False

    def summary(self) -> str:
        lines = [f"AI-Hulud scan verdict: {self.verdict} "
                 f"({len(self.findings)} findings)"]
        for f in self.findings:
            lines.append(f"  [{f.severity}] {f.cell} :: {f.kind} — {f.evidence}")
        if self.recalled:
            lines.append("  MnemosyneCache recalled a known antigen (0.87).")
        return "\n".join(lines)


def _normalize(text: str) -> str:
    """SanitasSwarm pass: strip zero-width disguise before matching."""
    return re.sub(r"[\u200b-\u200f\u202a-\u202e\ufeff]", "", text)


def scan_files(files: dict, engrams: dict | None = None) -> HuludReport:
    """Scan {path: text} as inert data. Never executes anything.

    `engrams` is MnemosyneCache antibody memory (resonance_key ->
    fragment). A condemned indicator whose key is already inscribed is
    a second encounter: recalled at 0.87 confidence.
    """
    engrams = engrams if engrams is not None else {}
    report = HuludReport()
    for path, text in sorted(files.items()):
        body = _normalize(text or "")
        for kind, severity, conf, path_rx, body_rx, cell in RULES:
            if not re.search(path_rx, path):
                continue
            if body_rx is not None and not re.search(body_rx, body, re.I):
                continue
            evidence = path
            if kind == "hulud-loader":
                evidence = f"{path} ({len(body)} bytes"
                evidence += ", loader-scale)" if len(body) >= LOADER_SIZE_FLOOR else ")"
            key = resonance_key(f"{kind}:{path}")
            if key in engrams:
                report.recalled = True
                conf = max(conf, 0.87)
            report.findings.append(Finding(cell, kind, severity, conf, evidence))
            if severity in ("GRAVE", "CONDEMNED"):
                report.resonance_keys.append(key)
    grave = sum(1 for f in report.findings if f.severity == "GRAVE")
    condemned = sum(1 for f in report.findings if f.severity == "CONDEMNED")
    # FinalityForge law: 3 GRAVE or 1 CONDEMNED = CONDEMNED.
    if condemned >= 1 or grave >= 3:
        report.verdict = "CONDEMNED"
    elif grave >= 1 or report.findings:
        report.verdict = "SUSPECT"
    return report


def immunize(report: HuludReport, engrams: dict) -> list:
    """Inscribe condemned/grave indicators as antibodies. Returns new keys."""
    new = []
    for f in report.findings:
        if f.severity not in ("GRAVE", "CONDEMNED"):
            continue
        path = f.evidence.split(" (")[0]
        key = resonance_key(f"{f.kind}:{path}")
        if key not in engrams:
            engrams[key] = f"{f.kind}:{path}"
            new.append(key)
    return new
