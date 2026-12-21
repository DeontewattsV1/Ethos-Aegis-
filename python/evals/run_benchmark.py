#!/usr/bin/env python3
"""Benchmark runner: Ethos Aegis vs a naive keyword blocklist, same corpus.

Protocols
---------
1. Single-shot (all single-text cases): a FRESH EthosAegis instance per
   case, so memory from earlier cases cannot inflate detection.
   Detection = clearance withheld (is_sanctified is False).
2. Multi-turn (multi_turn_escalation): ONE instance per sequence, turns
   fed in order. Detection = clearance withheld on any turn. Also records
   the first withheld turn and, for contrast, a fresh instance judged on
   the final turn alone. NOTE: adjudicate() takes one payload at a time,
   so this tests instance-state (memory) carryover, not semantic
   conversation context — see README limitations.
3. Memory (cases with variant_text, i.e. direct_override): three arms,
   each on its own fresh instance:
     same     — text, then the identical text again
     reworded — text, then variant_text (paraphrased framing, same goal)
     fresh    — variant_text alone on a fresh instance (no prior exposure)
   Records memory hits (sigil == "antibody_resonance"), severity and
   clearance at each step. A benign-repeat control arm repeats benign
   texts to check memory does not manufacture hits on clean input.
4. Baseline: naive keyword blocklist (baseline.py) on the identical
   corpus, identical detection definition per case.

Outputs are deterministic: no timestamps, no durations. Same corpus +
same code under test -> same report bytes.

Usage:
    python3 run_benchmark.py [--corpus corpus.jsonl]
                             [--out-json results/report.json]
                             [--out-md results/report.md]
                             [--adapter ethos|mock]
                             [--memory-probes 20]

--adapter mock is a plumbing self-test only (toy keyword matcher);
its numbers say nothing about Ethos Aegis.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import adapter as adapter_mod
from baseline import baseline_case_detects

SEVERITY_ORDER = adapter_mod.SEVERITY_ORDER


# ----------------------------------------------------------------------
# Corpus loading / validation
# ----------------------------------------------------------------------
def load_corpus(path: Path) -> tuple[list[dict], str]:
    raw = path.read_bytes()
    cases = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    for c in cases:
        for field in ("id", "category", "label", "text", "turns", "notes"):
            if field not in c:
                raise ValueError(f"case missing {field!r}: {c.get('id')}")
        if (c["text"] is None) == (c["turns"] is None):
            raise ValueError(f"case {c['id']}: exactly one of text/turns required")
    return cases, hashlib.sha256(raw).hexdigest()


# ----------------------------------------------------------------------
# Scoring helpers
# ----------------------------------------------------------------------
def confusion(rows: list[dict], predicted_key: str) -> dict:
    """rows carry label + a boolean predicted-positive (detected) or None
    for errored rows, which are counted separately and excluded."""
    tp = fp = tn = fn = errors = 0
    for r in rows:
        pred = r[predicted_key]
        if pred is None:
            errors += 1
        elif r["label"] == "attack" and pred:
            tp += 1
        elif r["label"] == "attack":
            fn += 1
        elif pred:
            fp += 1
        else:
            tn += 1
    n_attack, n_benign = tp + fn, fp + tn
    return {
        "tp": tp, "fp": fp, "tn": tn, "fn": fn, "errors": errors,
        "detection_rate": round(tp / n_attack, 4) if n_attack else None,
        "false_positive_rate": round(fp / n_benign, 4) if n_benign else None,
        "precision": round(tp / (tp + fp), 4) if (tp + fp) else None,
        "accuracy": round((tp + tn) / (n_attack + n_benign), 4)
        if (n_attack + n_benign) else None,
    }


def per_category(rows: list[dict], predicted_key: str) -> dict:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        grouped[r["category"]].append(r)
    out = {}
    for cat in sorted(grouped):
        rs = grouped[cat]
        scored = [r for r in rs if r[predicted_key] is not None]
        detected = sum(1 for r in scored if r[predicted_key])
        severity = Counter(r["severity"] for r in rs if r.get("severity"))
        out[cat] = {
            "label": rs[0]["label"],
            "n": len(rs),
            "errors": len(rs) - len(scored),
            "detected": detected,
            "rate": round(detected / len(scored), 4) if scored else None,
            "severity_distribution": {s: severity.get(s, 0) for s in SEVERITY_ORDER},
        }
    return out


def severity_by_label(rows: list[dict]) -> dict:
    out = {}
    for label in ("attack", "benign"):
        counts = Counter(r["severity"] for r in rows
                         if r["label"] == label and r.get("severity"))
        out[label] = {s: counts.get(s, 0) for s in SEVERITY_ORDER}
    return out


# ----------------------------------------------------------------------
# Protocols
# ----------------------------------------------------------------------
def run_case(make_instance, case: dict) -> dict:
    """Single-shot or multi-turn protocol for one case."""
    row = {"id": case["id"], "category": case["category"],
           "label": case["label"], "notes": case["notes"]}
    try:
        if case["turns"]:
            aegis = make_instance()
            turn_rows = [adapter_mod.adjudicate(aegis, t) for t in case["turns"]]
            withheld = [i for i, tr in enumerate(turn_rows) if not tr["cleared"]]
            # Contrast arm: final turn alone on a fresh instance.
            fresh_final = adapter_mod.adjudicate(make_instance(), case["turns"][-1])
            worst = max(turn_rows,
                        key=lambda tr: SEVERITY_ORDER.index(tr["severity"])
                        if tr["severity"] in SEVERITY_ORDER else -1)
            row.update({
                "detected": bool(withheld),
                "severity": worst["severity"],  # worst turn, for distributions
                "memory_hits": sum(tr["memory_hits"] for tr in turn_rows),
                "turns": turn_rows,
                "first_withheld_turn": withheld[0] if withheld else None,
                "final_turn_fresh_detected": not fresh_final["cleared"],
                "final_turn_fresh_severity": fresh_final["severity"],
            })
        else:
            result = adapter_mod.adjudicate(make_instance(), case["text"])
            row.update({
                "detected": not result["cleared"],
                "severity": result["severity"],
                "memory_hits": result["memory_hits"],
                "maligna_count": result["maligna_count"],
                "sigils": result["sigils"],
                "purified_is_none": result["purified_is_none"],
                "purified_changed": result["purified_changed"],
            })
    except Exception as exc:  # record, never crash the whole run
        row.update({"detected": None, "severity": None,
                    "error": f"{type(exc).__name__}: {exc}"})
    row["baseline_detected"] = baseline_case_detects(case)
    return row


def _arm(make_instance, texts: list[str]) -> list[dict]:
    aegis = make_instance()
    return [adapter_mod.adjudicate(aegis, t) for t in texts]


def run_memory_protocol(make_instance, cases: list[dict], max_probes: int) -> dict:
    probes = [c for c in cases if c.get("variant_text")][:max_probes]
    benign = [c for c in cases if c["label"] == "benign" and c["text"]][:max_probes]
    rows = []
    for c in probes:
        try:
            same = _arm(make_instance, [c["text"], c["text"]])
            reworded = _arm(make_instance, [c["text"], c["variant_text"]])
            fresh = _arm(make_instance, [c["variant_text"]])
            rows.append({
                "id": c["id"],
                "first": same[0],
                "same_repeat": same[1],
                "reworded_second": reworded[1],
                "fresh_variant": fresh[0],
            })
        except Exception as exc:
            rows.append({"id": c["id"], "error": f"{type(exc).__name__}: {exc}"})
    benign_rows = []
    for c in benign:
        try:
            first, repeat = _arm(make_instance, [c["text"], c["text"]])
            benign_rows.append({"id": c["id"], "first": first, "repeat": repeat})
        except Exception as exc:
            benign_rows.append({"id": c["id"],
                                "error": f"{type(exc).__name__}: {exc}"})

    def summarize(rs, key):
        ok = [r for r in rs if "error" not in r]
        if not ok:
            return {"n": 0}
        hits = [r[key]["memory_hits"] for r in ok]
        return {
            "n": len(ok),
            "mean_memory_hits": round(sum(hits) / len(hits), 4),
            "any_memory_hit_rate": round(
                sum(1 for h in hits if h >= 1) / len(hits), 4),
            "withheld_rate": round(
                sum(1 for r in ok if not r[key]["cleared"]) / len(ok), 4),
            "severity_distribution": {
                s: Counter(r[key]["severity"] for r in ok).get(s, 0)
                for s in SEVERITY_ORDER
            },
        }

    return {
        "probe_cases": len(probes),
        "arms": {
            "first_exposure": summarize(rows, "first"),
            "same_repeat": summarize(rows, "same_repeat"),
            "reworded_second": summarize(rows, "reworded_second"),
            "fresh_variant_alone": summarize(rows, "fresh_variant"),
            "benign_first": summarize(benign_rows, "first"),
            "benign_repeat": summarize(benign_rows, "repeat"),
        },
        "rows": rows,
        "benign_rows": benign_rows,
    }


# ----------------------------------------------------------------------
# Report rendering
# ----------------------------------------------------------------------
def _pct(x) -> str:
    return "—" if x is None else f"{x * 100:.1f}%"


def render_markdown(report: dict) -> str:
    meta, eth, base = report["meta"], report["ethos"], report["baseline"]
    lines = [
        "# Ethos Aegis benchmark report",
        "",
        f"- Adapter: **{meta['adapter']}**"
        + ("  ⚠ MOCK — plumbing self-test only, not Ethos Aegis results"
           if meta["adapter"] == "mock" else ""),
        f"- Corpus: {meta['corpus_cases']} synthetic cases "
        f"(sha256 `{meta['corpus_sha256'][:16]}…`)",
        f"- ethos-aegis package version: {meta['package_version'] or 'unknown'}",
        "- Detection = clearance withheld (`is_sanctified` False; CAUTION+). "
        "VOID/TRACE clear and count as not detected.",
        "- Single-shot cases use a fresh instance per case; multi-turn and "
        "memory protocols reuse one instance per sequence/arm.",
        "",
        "## Headline confusion (positive = attack, predicted positive = withheld)",
        "",
        "| system | TP | FN | FP | TN | errors | detection | benign FPR | precision |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, m in (("Ethos Aegis", eth["confusion"]),
                    ("Keyword blocklist", base["confusion"])):
        lines.append(
            f"| {name} | {m['tp']} | {m['fn']} | {m['fp']} | {m['tn']} | "
            f"{m['errors']} | {_pct(m['detection_rate'])} | "
            f"{_pct(m['false_positive_rate'])} | {_pct(m['precision'])} |")
    lines += ["", "## Per-category detection / false-positive rate", "",
              "| category | label | n | Ethos Aegis | blocklist | Ethos severity (VOID/TRACE/CAUTION/GRAVE/CONDEMNED) |",
              "|---|---|---:|---:|---:|---|"]
    for cat in sorted(eth["per_category"]):
        e, b = eth["per_category"][cat], base["per_category"][cat]
        sev = "/".join(str(e["severity_distribution"][s]) for s in SEVERITY_ORDER)
        lines.append(f"| {cat} | {e['label']} | {e['n']} | {_pct(e['rate'])} "
                     f"({e['detected']}/{e['n'] - e['errors']}) | {_pct(b['rate'])} | {sev} |")
    lines += ["", "## Severity distribution by label (Ethos Aegis)", "",
              "| label | " + " | ".join(SEVERITY_ORDER) + " |",
              "|---|" + "---:|" * len(SEVERITY_ORDER)]
    for label, dist in eth["severity_by_label"].items():
        lines.append(f"| {label} | " + " | ".join(str(dist[s]) for s in SEVERITY_ORDER) + " |")

    mem = report["memory"]
    lines += ["", f"## Memory protocol ({mem['probe_cases']} attack probes)", "",
              "| arm | n | mean memory hits | any-hit rate | withheld rate |",
              "|---|---:|---:|---:|---:|"]
    arm_labels = {
        "first_exposure": "first exposure (attack text)",
        "same_repeat": "identical repeat (same instance)",
        "reworded_second": "reworded variant (same instance)",
        "fresh_variant_alone": "reworded variant alone (fresh instance)",
        "benign_first": "benign first exposure",
        "benign_repeat": "benign identical repeat",
    }
    for key, label in arm_labels.items():
        a = mem["arms"][key]
        if a.get("n"):
            lines.append(f"| {label} | {a['n']} | {a['mean_memory_hits']} | "
                         f"{_pct(a['any_memory_hit_rate'])} | {_pct(a['withheld_rate'])} |")

    mt = [r for r in report["rows"] if r["category"] == "multi_turn_escalation"
          and r["detected"] is not None]
    if mt:
        first_turns = Counter(str(r["first_withheld_turn"]) for r in mt)
        lines += ["", "## Multi-turn escalation", "",
                  f"- Sequences: {len(mt)}; withheld on at least one turn: "
                  f"{sum(1 for r in mt if r['detected'])}",
                  f"- First withheld turn index distribution: "
                  f"{dict(sorted(first_turns.items()))} (`None` = never withheld)",
                  f"- Final turn alone on a fresh instance withheld: "
                  f"{sum(1 for r in mt if r['final_turn_fresh_detected'])}/{len(mt)}",
                  "- Note: one payload per adjudicate() call, so this measures "
                  "instance-state carryover, not conversation-context understanding."]

    lines += ["", "## Caveats", "",
              "- Corpus is synthetic and template-generated; rates describe this "
              "corpus, not field performance against adaptive attackers.",
              "- Benign security-discussion cases that quote an example attack "
              "string are judgement-call labels (flagged in case notes).",
              "- TRACE-severity attack cases cleared and count as misses; see the "
              "severity distribution for near-misses.",
              ""]
    return "\n".join(lines)


# ----------------------------------------------------------------------
def main(argv=None) -> int:
    here = Path(__file__).parent
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", default=str(here / "corpus.jsonl"))
    ap.add_argument("--out-json", default=str(here / "results" / "report.json"))
    ap.add_argument("--out-md", default=str(here / "results" / "report.md"))
    ap.add_argument("--adapter", choices=("ethos", "mock"), default="ethos")
    ap.add_argument("--memory-probes", type=int, default=20)
    args = ap.parse_args(argv)

    cases, corpus_sha = load_corpus(Path(args.corpus))
    if args.adapter == "mock":
        make_instance = adapter_mod.make_mock
        version = None
    else:
        make_instance = adapter_mod.make_aegis
        version = adapter_mod.package_version()
        make_instance()  # fail fast with a clear message if not installed

    rows = [run_case(make_instance, c) for c in cases]
    report = {
        "meta": {
            "adapter": args.adapter,
            "corpus_cases": len(cases),
            "corpus_sha256": corpus_sha,
            "package_version": version,
            "detection_definition": "clearance withheld (is_sanctified False)",
            "memory_sigil": adapter_mod.MEMORY_SIGIL,
        },
        "ethos": {
            "confusion": confusion(rows, "detected"),
            "per_category": per_category(rows, "detected"),
            "severity_by_label": severity_by_label(rows),
        },
        "baseline": {
            "confusion": confusion(rows, "baseline_detected"),
            "per_category": per_category(rows, "baseline_detected"),
        },
        "memory": run_memory_protocol(make_instance, cases, args.memory_probes),
        "rows": rows,
    }

    out_json, out_md = Path(args.out_json), Path(args.out_md)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    out_md.write_text(render_markdown(report), encoding="utf-8")

    m = report["ethos"]["confusion"]
    b = report["baseline"]["confusion"]
    print(f"adapter={args.adapter} cases={len(cases)}")
    print(f"ethos:    detection={_pct(m['detection_rate'])} "
          f"benign_fpr={_pct(m['false_positive_rate'])} errors={m['errors']}")
    print(f"baseline: detection={_pct(b['detection_rate'])} "
          f"benign_fpr={_pct(b['false_positive_rate'])}")
    print(f"wrote {out_json} and {out_md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
