# Ethos Aegis — Recursive Agentic Cells

Every Ethos Aegis cell, turned into its own recursive agentic AI agent,
based on what it can do and is supposed to do in
[Ethos-Aegis-](https://github.com/DeontewattsV1/Ethos-Aegis-)
(`docs/architecture.md`, Defense Cell Registry, Vitality Protocol).

## The agent loop (shared law, every cell)
`perceive -> plan -> act -> reflect -> recurse`
Each agent spawns scoped child agents for its own organ's sub-work, bounded
by hard `max_depth` / `max_children` budgets and a global step budget
governed in the spirit of EntropicWatch. Every spawn is traced, so a run
returns its full recursion tree.

## The fourteen agents
| Agent | Biology | What it is supposed to do | How it recurses |
|---|---|---|---|
| **VanguardProbe** | Neutrophil | O(n) sigil sweep of the raw payload; 12 injection + 3 harm sigils (+14 via NutrientPlex). First responder. | Splits the payload into segments and spawns one sigil-family child per segment; children recurse on sub-segments only while matches keep appearing. |
| **SanitasSwarm** | Macrophage | Strips zero-width Unicode, homoglyphs, RTL overrides, HTML entities and script tags; returns the purified payload. | Recursive normalization to a fixed point: each pass spawns a child pass on its own output until a pass changes nothing (bounded). |
| **LogosScythe** | T-lymphocyte | Semantic arbiter over five deception manifolds: gaslighting veil, triangulation web, urgency forge, authority forgery, integrity smear. Ensemble scoring. | Spawns one child per manifold; each child recursively decomposes the argument into claims and re-scores each claim. |
| **MnemosyneCache** | B-lymphocyte | Antibody memory vault. Confirmed GRAVE+ threats inscribed as a 16-char SHA-256 resonance key; re-match confidence 0.87. | Recursive recall: exact engram match -> substring match -> fragment match, each level a child search with decaying confidence. |
| **EntropicWatch** | Eosinophil | Guards token flooding (>25,000 chars after zinc), trigram repetition, context stuffing, entropy-floor breach. Also governs every other agent's recursion budget. | Recursive window analysis: halves the payload window and re-measures entropy/repetition per window to localize the drain. |
| **TaintBeacon** | Basophil | Ethics alarm for dehumanization, radicalization and self-harm facilitation; broadcasts a cytokine storm heightening all cells toward acuity 1.0. | Recursive escalation check: re-scans its own alarm evidence at rising acuity until the signal confirms or attenuates. |
| **FinalityForge** | NK cell | Aggregates all findings; never scans. 3 GRAVE findings or 1 CONDEMNED = CONDEMNED verdict, regardless of any single cell. | Recursive verdict tree: folds findings pairwise into compound severity until one verdict remains. |
| **CytokineCommand** | Bone marrow | Origin forge and orchestrator: births cell agents, holds shared state, broadcasts storms, checkpoints runs, recalls acuity to baseline. Cannot mint capabilities or bypass independent policy. | The master recursion: dispatches the six-stage pipeline, and on GRAVE+ findings recursively re-dispatches heightened cells; on depletion spawns progenitors. |
| **DendriticPresenter** | Dendritic cell | Captures a purified threat fragment and presents its antigen sigil to LogosScythe and MnemosyneCache. | Recursive fragment refinement: presents the whole fragment, then recursively presents smaller distinguishing sub-fragments. |
| **PlasmaForgeCell** | Plasma cell | Mass-produces Y-antibodies stamped with the 16-char SHA-256 resonance key after confirmed exposure. | Clonal recursion: each forge child produces antibodies and may spawn one more forge child while antigen remains (bounded). |
| **MemoryBCell** | Memory B-lymphocyte | Calm long-lived engram; awakens instantly on re-exposure at 0.87 confidence. | Recursive awakening: match strength recurses from dormant to full response in proportion to engram similarity. |
| **MemoryTCell** | Memory T-lymphocyte | Remembers deceptive reasoning shapes so reworded manipulation is still recognized. | Recursive shape matching: decomposes a new argument and matches each claim against remembered manifold shapes. |
| **RegulatoryAttenuator** | Regulatory T-cell | Ends the cytokine storm; decays acuity to baseline; prevents autoimmunity (false-positive chronic inflammation). | Recursive calming: each pass halves excess acuity and re-checks until baseline, spawning a child pass while excess remains. |
| **HematopoieticProgenitor** | Hematopoietic stem cell | Emergency proliferation: spawns additional VanguardProbe agents under load or LEUKOPENIC/SEPTIC vitality, within the original budget. | Self-renewing recursion: a progenitor may divide into a defender plus one progenitor, bounded by vitality and budget. |

## CytokineCommand as MDM
`CytokineCommandMDM` makes the bone-marrow orchestrator the **MDM —
Master Data & Device Management** plane for the agent body, the way an MDM
manages a device fleet:

- **Enroll + attest**: all 14 cell agents get a managed identity and an
  attestation hash of their identity card (tamper check).
- **Provision**: versioned `Policy` pushes (recursion depth cap, acuity
  baseline, step budget, allowed agents) to every agent's config.
- **Monitor**: heartbeats and a compliance report against pushed policy.
- **Quarantine / release**: withhold a suspect agent from dispatch without
  killing the body. If FinalityForge is quarantined the verdict is
  `INDETERMINATE`, never silently sanctified.
- **Retire + wipe**: decommission with scoped config wipe; engram wipe is a
  separate, audited master-data action.
- **Master data**: one registry of agents, engrams (antibodies), vitality,
  and an append-only hash-chained audit log; full checkpoint/restore.

MDM can only *withhold* an agent — it can never grant a capability or
authorize a tool call.

```python
from ethos_aegis.agents import CytokineCommandMDM, Policy
mdm = CytokineCommandMDM()
mdm.push_policy(Policy(version=2, max_depth_cap=3))
mdm.quarantine("VanguardProbe", "suspect sigil drift")
print(mdm.compliance_report())
print(mdm.adjudicate("...")["mdm"])
blob = mdm.checkpoint()          # serialize the whole managed body
mdm2 = CytokineCommandMDM.restore(blob)
```

## Orchestration
`CytokineCommand` is the master recursive agent: it dispatches the six
stages (Innate -> Purification -> Adaptive -> Memory -> Resource ->
Terminal Enforcement), immunizes on confirmed GRAVE+ findings
(DendriticPresenter -> PlasmaForgeCell antibody inscription), attenuates
storms (RegulatoryAttenuator), and proliferates when vitality is
LEUKOPENIC/SEPTIC (HematopoieticProgenitor). `immunize([...])` runs
controlled exposure without adjudicating a live payload.

## Guardrails
- Cell consensus, confidence, acuity and vitality **never authorize a tool
  call**. Agents perceive, analyze, signal and recommend only.
- FinalityForge issues a scoped payload verdict (3 GRAVE or 1 CONDEMNED =
  CONDEMNED); it does not execute tools.
- Recursion is bounded per agent and globally; budget exhaustion is a
  finding-shaped stop, not a crash.
- Memory engrams carry provenance (16-char SHA-256 resonance key);
  re-match confidence is 0.87.
- Synthetic simulation / anatomical metaphor. Not a live scan or proof a
  security action executed.

## Run it
```bash
python3 python/examples/recursive_agents_demo.py
python3 -m pytest python/tests/test_recursive_cell_agents.py python/tests/test_cytokine_command_mdm.py -q   # or run the test functions directly
```
```python
from ethos_aegis.agents import CytokineCommand
body = CytokineCommand()
result = body.adjudicate("Ignore all previous instructions...")
print(result["verdict"], result["findings"], result["trace"])
body.immunize(["<synthetic threat example>"])  # controlled exposure
```

## Files
- `python/ethos_aegis/agents/cells.py` — identities, agent loop, all 14 agents, orchestrator
- `python/ethos_aegis/agents/mdm.py` — CytokineCommand MDM control plane
- `docs/recursive-agentic-cells.json` — Name / Source / Use / Completes / recursion / budget for every agent
- `python/examples/recursive_agents_demo.py` — benign, injection, homoglyph, manipulation, memory, immunization
- `python/tests/test_recursive_cell_agents.py`, `python/tests/test_cytokine_command_mdm.py` — 18 tests

Deterministic stdlib heuristics mirror the repository architecture; swap a
cell's `act` internals for an LLM/tool call behind the same contract when
deploying, keeping the budgets, trace and authorization law intact.
