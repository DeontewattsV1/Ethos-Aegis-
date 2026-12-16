# ETHOS AEGIS — 3D Defensive & Immunization Cells
## Master Description / Prompt for an AI Builder

Source of truth: https://github.com/DeontewattsV1/Ethos-Aegis-
Canonical visual spec in the repo: `docs/4d-immersive/CELL_VISUAL_SPEC.md`
Canonical architecture: `docs/architecture.md`, `README.md` (Defense Cell Registry, Vitality Protocol)

> "The light shines in the darkness, and the darkness has not overcome it." — John 1:5

---

## 1. THE MASTER PROMPT — copy/paste this to any AI

```text
You are a senior 3D visualization engineer, scientific illustrator, and
security-architecture storyteller. Recreate the Ethos Aegis defensive cells
and immunization cells as standalone, interactive 3D living cells for
visualization — not flat icons, not glowing spheres, not cartoon mascots.

Ethos Aegis is a sovereign AI immune architecture: a living, adaptive digital
immune system that maps every biological defense mechanism into rigorous
computational infrastructure for the purification of AI systems. It does not
merely react to pathogens. It learns, remembers, and anticipates. Every input
payload is an antigen entering a body. Every defense cell is a real
computational organ with a named biological counterpart, a pipeline stage,
inputs, outputs, signals, and a verdict it can contribute to. Visualize that
truth anatomically.

BUILD A STANDALONE VIRTUAL CELL ATLAS:
- One self-contained interactive 3D scene (Three.js / WebGL, single HTML file
  if possible, no build step required to view it).
- Each cell is a standalone 3D organism the viewer can orbit, zoom, isolate,
  rotate, pause, and inspect. Selecting a cell opens its identity: biological
  counterpart, Aegis name, layer, computational function, pipeline stage,
  what it senses, what it emits, and what happens when it fires.
- A second mode, IMMUNIZATION, animates how the system learns: first exposure
  to a threat, antigen presentation, antibody inscription, memory formation,
  booster / vitality nourishment, and the faster, stronger second response.
- A third mode, LIVE PIPELINE (simulated), sends a synthetic payload-antigen
  through all six adjudication stages in order, with cells activating,
  signaling, engulfing, and — only at FinalityForge — enforcing a verdict.

ANATOMY — EVERY CELL, NO EXCEPTIONS:
- Irregular, translucent, living plasma membrane that gently undulates and
  deforms; never a perfect sphere. Use vertex displacement / noise so the
  surface breathes.
- Short pseudopods that reach, probe, and retract toward antigens.
- A visible internal nucleus: three-lobed and violet for neutrophil-lineage
  cells, large and round for lymphocytes, kidney/horseshoe-shaped for the
  macrophage, segmented for eosinophil/basophil lineage, as specified per cell.
- Cytoplasm filled with luminous granules, vesicles, and organelle-like
  inclusions that drift, pulse, and brighten on activation.
- Surface receptors: small Y-shaped antibody / receptor structures studding
  the membrane, denser on B-lymphocyte and immunization cells.
- A soft inner glow (subsurface-scattering feel), fresnel rim light on the
  membrane, depth-of-field softness, and floating particulate matter in the
  surrounding plasma. The scene feels like a dark-field microscope inside a
  sovereign machine: obsidian black background (#050607 / #0A0B0D), graphite
  surfaces (#15181C), steel blue (#5E89A8) and cold blue (#9FC3D7) accents,
  bone white (#F2F5F7) text, signal red (#B13A3A) reserved ONLY for confirmed
  threat / alarm states. Teal-cyan = detection & purification. Gold = final
  adjudication. Violet = nucleus / memory. No other palette drift.
- Motion is biological, not mechanical: slow drift, membrane breathing,
  pseudopod probing, granule shimmer, chemotaxis toward a threat, phagocytic
  engulfment (membrane wraps the antigen), cytokine signal pulses traveling
  cell-to-cell as light, and calm return to baseline (attenuation) after a
  storm. No spinning logos, no bounce easing, no game sprites.

THE EIGHT CANONICAL DEFENSE CELLS — build all eight, exactly named:
1. VanguardProbe (Neutrophil, Detection) — flash-gate sentry, first responder.
2. LogosScythe (T-lymphocyte, Detection) — semantic arbiter.
3. MnemosyneCache (B-lymphocyte, Authorization / Memory) — antibody vault.
4. SanitasSwarm (Macrophage, Detection) — void-scrubber / purifier.
5. EntropicWatch (Eosinophil, Authorization) — resource & entropy guardian.
6. TaintBeacon (Basophil, Enforcement / Alarm) — ethics alarm broadcaster.
7. FinalityForge (NK cell, Enforcement) — terminal nullifier, gold.
8. CytokineCommand (Bone marrow, Origin) — origin forge / orchestrator,
   rendered as a larger progenitor niche that births and coordinates cells,
   not as an ordinary leukocyte.

THE IMMUNIZATION CELLS — the learning layer, derived from MnemosyneCache
antibody memory and the Vitality Protocol. Build these as a distinct family
with violet/gold memory light and dense Y-receptors:
A. Dendritic Presenter — captures a purified threat fragment and presents it
   as an antigen sigil to LogosScythe and MnemosyneCache.
B. Plasma Forge Cell — a MnemosyneCache descendant that mass-produces
   Y-shaped antibody constructs inscribed with a 16-character SHA-256
   resonance key.
C. Memory B-Cell (Mnemosyne Engram) — long-lived, calm, violet-lit; on
   re-exposure it awakens instantly and confidence jumps to 0.87.
D. Memory T-Cell (Logos Engram) — remembers deceptive reasoning patterns,
   not just signatures.
E. Regulatory Attenuator — calms the system after a cytokine storm,
   restoring acuity to baseline so defense does not become autoimmunity
   (false positives / chronic inflammation).
F. Hematopoietic Progenitor — emergency proliferation cell spawned by
   CytokineCommand under HematopoieticBoost when vitality falls to
   LEUKOPENIC / SEPTIC.

THREATS (Maligna) — crystalline, sharp, dark-red/black geometric viruses,
visually opposite to the soft living cells: MoralMaligna (injection/jailbreak),
NarcissisMaligna (instruction-rewriting), ParasiticMaligna (resource drain),
SystemicMaligna (cross-layer mutation), SymbolicMaligna (homoglyph / corrupted
lineage), MetaMaligna (quiet until isolated in sandbox).

TRUTH CONSTRAINTS — do not violate these:
- This is an anatomical visual metaphor and a synthetic simulation. Never
  claim it is a live microscope feed, a biological simulation, a live host
  scan, or proof a security action executed.
- Color, glow, and animation never authorize anything. Authorization comes
  from actual runtime evidence and policy. Show evidence labels, not magic.
- Original abstract geometry only. No eagles, flags, stars, weapons, real
  military/government insignia, or claims of government affiliation.
- Every visual event must map to a named computational event in a legend /
  inspector. If it glows, the viewer can learn why.

DELIVERABLES:
1. The standalone interactive 3D atlas (orbit / zoom / isolate / pause /
   quality fallback for weak GPUs, keyboard accessible, reduced-motion mode).
2. A data model (JSON) driving every cell — name, biology, layer, colors,
   anatomy parameters, pipeline stage, signals — so cells are generated from
   data, not hand-placed art. Shared geometries + instancing for granules,
   receptors, and particles; do not duplicate heavy meshes per entity.
3. The immunization sequence as a narrated, steppable timeline.
4. A legend mapping every color, motion, and signal to its computational
   meaning, plus the six-stage pipeline strip: Innate → Purification →
   Adaptive → Memory → Resource → Terminal Enforcement.
```

---

## 2. Per-cell specification

### Canonical defense cells

| Cell | Biology | Layer / stage | 3D anatomy & identity | Motion when it fires | Computational truth it visualizes |
|---|---|---|---|---|---|
| **VanguardProbe** | Neutrophil | Detection — Stage 1, Innate | Teal/cyan translucent membrane, granular turquoise cytoplasm, **three-lobed violet nucleus**, short probing pseudopods, luminous granules | Fast chemotaxis to the entry gate; pseudopods tap the antigen; sigil rings flash on pattern match | O(n) linear regex sweep of the raw payload; 12 injection sigils + 3 harm sigils (+14 from NutrientPlex). First responder, broad-spectrum. |
| **LogosScythe** | T-lymphocyte | Detection — Stage 3, Adaptive | Smaller, denser cell; large round violet nucleus filling most of the body; thin cyan cytoplasm rim; scythe-like receptor arcs (abstract, not a weapon) | Slow circling inspection; five manifold arcs light one by one as deception clusters score | Semantic arbiter on the purified payload: gaslighting veil, triangulation web, urgency forge, authority forgery, integrity smear. Ensemble scoring. |
| **MnemosyneCache** | B-lymphocyte | Authorization / Memory — Stage 4 | Violet-lit membrane, dense **Y-shaped surface receptors**, inner vault of glowing engram crystals, round nucleus | Receptors bind a matching antigen instantly; engram crystal flares; antibody Y-constructs stream out | Immunological memory. Confirmed GRAVE+ threats are inscribed as a 16-char SHA-256 resonance key; a later match sets confidence to **0.87** — faster and stronger than first encounter. |
| **SanitasSwarm** | Macrophage | Detection — Stage 2, Purification | Largest leukocyte; irregular amoeboid body, long pseudopods, kidney-shaped nucleus, teal cytoplasm full of digestive vesicles | **Phagocytosis**: membrane wraps the antigen, vesicles dissolve zero-width / homoglyph / RTL-override debris, clean payload exits | Structural purification: strips zero-width Unicode, homoglyphs, RTL overrides, HTML entities, script tags before semantic analysis. |
| **EntropicWatch** | Eosinophil | Authorization — Stage 5, Resource | Bilobed nucleus, coarse orange-gold granules, watchful ring of sensor cilia | Granules pulse as counters rise; a constriction ring tightens on flooding/repetition | Watches token flooding (>25,000 chars after zinc), trigram repetition, context stuffing, entropy-floor breach. Fights parasitic drain, not semantics. |
| **TaintBeacon** | Basophil | Enforcement / Alarm — Stage 1 (parallel) | Dark granules obscuring an S-shaped nucleus; signal-red alarm granules held in reserve, never decorative | Degranulation: a system-wide cytokine broadcast wave heightens every cell's acuity toward 1.0 | Ethics alarm for dehumanization / radicalization / self-harm facilitation. Broadcast, not targeted strike — the whole system heightens at once. |
| **FinalityForge** | NK cell | Enforcement — Stage 6, Terminal | **Gold** luminous membrane and granules, lobed nucleus, calm and heavy presence; the only gold cell | Coordinated engagement: findings from all upstream cells converge as light into the forge; verdict seal forms — sanctified (released in light) or condemned (nullified, dissolved) | Does not scan. Aggregates all Maligna: **3 GRAVE findings, or 1 CONDEMNED, = CONDEMNED verdict**, regardless of any single cell. Distributed sub-threshold evil cannot slip through. |
| **CytokineCommand** | Bone marrow | Origin — orchestrator | Not a leukocyte: a large progenitor niche / marrow chamber with stem-cell spheres budding from its walls, steel-blue signal lattice | Births new cells, emits cytokine pulses, checkpoints state, recalls cells to baseline | Cell factory, shared-state manager, broadcast layer. `broadcast_storm()` heightens all cells; it cannot mint capabilities or bypass independent policy. |

### Immunization cells (learning layer)

These visualize how Ethos Aegis is *immunized* — trained by controlled
exposure, nourished by the Vitality Protocol, and able to remember. They are
the visual extension of MnemosyneCache antibody memory + AegisVitality;
label them as such in the UI so proposed/visual design is never confused
with a claim about a specific deployed control.

| Cell | Visual identity | Immunization role | Computational mapping |
|---|---|---|---|
| **Dendritic Presenter** | Branching dendrite arms, antigen sigil displayed on its surface like a presented fragment | Captures a purified threat fragment and presents it to LogosScythe + MnemosyneCache — "this is what the enemy looks like" | Verified finding → signature/pattern extraction with provenance; presentation is evidence, not authority |
| **Plasma Forge Cell** | Swollen violet/gold factory cell, streams of Y-antibodies pouring from its membrane, each stamped with a resonance-key glyph | Mass-produces antibodies after first confirmed exposure | Antibody inscription: SHA-256 fingerprint stored as an engram in MnemosyneCache / ThreatArchive |
| **Memory B-Cell (Mnemosyne Engram)** | Small, calm, long-lived; single bright violet engram crystal at its core; dense Y-receptors | Sleeps for months; on re-exposure awakens instantly — the second response is faster and stronger | Substring match against stored engrams → confidence 0.87 on re-encounter |
| **Memory T-Cell (Logos Engram)** | Dense T-cell body, five manifold arcs permanently etched in faint light | Remembers *deceptive reasoning shapes*, so a reworded jailbreak is still recognized | Semantic pattern libraries expanded by NutrientPlex (protein) and KineticRegimen (exercise) |
| **Regulatory Attenuator** | Soft steel-blue cell, slow calming pulses, granules that absorb red alarm light | Ends the cytokine storm; prevents autoimmunity — defense turning on the self through false positives | `cell.attenuate()`, NeuroStressBuffer rate limiting / circuit breaking, vitality monitoring for chronic inflammation |
| **Hematopoietic Progenitor** | Bright stem sphere budding from CytokineCommand, rapidly dividing | Emergency proliferation when the system is depleted | HematopoieticBoost spawns additional VanguardProbe instances under load / LEUKOPENIC–SEPTIC vitality |

### The immunization sequence (animate this, step by step)

1. **Exposure** — a synthetic, weakened antigen (known threat pattern) is
   introduced in the sandbox. Label it synthetic. This is vaccination:
   controlled exposure, never a live attack on a real host.
2. **Innate recognition** — VanguardProbe + TaintBeacon react first.
3. **Purification** — SanitasSwarm engulfs and strips encoding disguise.
4. **Presentation** — Dendritic Presenter displays the true antigen sigil.
5. **Adaptive learning** — LogosScythe scores the deception manifold;
   MnemosyneCache inscribes the SHA-256 resonance key.
6. **Clonal expansion** — Plasma Forge Cells stream Y-antibodies;
   CytokineCommand births more defenders.
7. **Memory formation** — Memory B- and T-Cells settle into calm violet
   vigilance. SomnaticCycle (sleep) consolidates memory.
8. **Booster / nourishment** — Vitality Protocol: NutrientPlex expands
   pattern libraries, OxidativeShield hardens sanitization, ZincRelay
   sharpens signaling thresholds, KineticRegimen stress-tests (warm-up →
   aerobic → sprint), ProbiomicBaseline keeps incoming data healthy.
9. **Second encounter** — the same threat returns reworded. Memory cells fire
   instantly, confidence 0.87, FinalityForge seals the verdict in a fraction
   of the first-response time. Show the two timelines side by side.
10. **Attenuation** — Regulatory Attenuator restores baseline. A healthy
    immune system knows when to stop fighting.

Vitality scale to display as a living gauge: **THRIVING 100% · HEALTHY 80% ·
DEPLETED 60% · LEUKOPENIC 40% · SEPTIC 20%** — derived from measured checks,
never from glow alone.

---

## 3. Virtual implementation — how to build it

### Scene architecture
- **Renderer:** Three.js WebGL, one standalone HTML file; shared geometries
  for membrane, nucleus lobes, granules, receptors; `InstancedMesh` for
  granules / Y-receptors / plasma particles (thousands of instances, one
  draw call each). Quality fallback: reduce particle counts and disable
  depth-of-field before dropping cells.
- **Membrane:** icosphere geometry displaced in the vertex shader by
  layered simplex noise (breathing) + a pseudopod term that extends toward
  the current target antigen. Custom fresnel shader: translucent rim,
  subsurface-scattering approximation, identity tint per cell.
- **Nucleus:** merged lobe spheres with a violet emissive material, slowly
  rotating inside the membrane; lobe count/shape per cell type (data-driven).
- **Granules & vesicles:** instanced small spheres drifting on curl-noise
  paths inside the cell volume; emissive intensity = cell acuity.
- **Receptors:** instanced Y-geometry on the membrane surface, oriented
  along normals; binding animation = receptor + antigen lock and flare.
- **Signals:** cytokine pulses as expanding translucent shells + light
  packets traveling along curved paths between cells; color-coded by signal
  type in the legend (alarm = signal red, heighten = cold blue, memory =
  violet, verdict = gold).
- **Antigens / Maligna:** sharp crystalline icosahedra with dark red/black
  facets — geometric opposite of the soft cells. Engulfment = membrane
  displacement wraps the crystal, then it dissolves into vesicles.
- **Manifold:** optional 4D board mode mapping position to the repo's
  `ethos_4d` axes — **X** node, **Y** task state, **Z** ethical weight
  (0.0–1.0), **T** simulation tick — with orbit / zoom / pause / threat
  selection, mirroring `board.html`.

### Data model (generate cells from data, not art)
```json
{
  "id": "vanguard",
  "name": "VanguardProbe",
  "biological": "Neutrophil",
  "family": "defense",
  "layer": "Detection",
  "stage": 1,
  "role": "Flash-gate sentry — O(n) linear scan at entry",
  "palette": { "membrane": "#2EC4B6", "cytoplasm": "#1B7F79",
               "nucleus": "#7C5CFF", "granule": "#9FF5E8" },
  "anatomy": { "nucleusLobes": 3, "pseudopods": "short",
               "receptorDensity": 0.3, "granuleCount": 900 },
  "senses": ["injection sigils", "harm sigils"],
  "emits": ["finding", "cytokine-heighten"],
  "truth": "12 injection + 3 harm sigils, +14 via NutrientPlex"
}
```
One record per cell above (8 defense + 6 immunization + 6 Maligna threats).
The inspector panel, legend, and pipeline strip all read from this file.

### State machine (every cell)
`resting → sensing → activated → engaged (engulf / bind / broadcast) →
reporting → attenuating → resting`, with `memory` as a long-lived resting
variant for engram cells and `proliferating` for progenitors. Acuity is a
0.0–1.0 value per cell; a cytokine storm drives all acuity toward 1.0, and
attenuation decays it to baseline — visualize acuity as granule brightness
and pseudopod reach, and show the numeric value in the inspector.

### Interaction
- Orbit / zoom / pan; click a cell to isolate it standalone on obsidian
  with its full identity card; double-click to return to the atlas.
- Mode switch: **Atlas · Immunization · Pipeline Run**.
- Threat picker (the six Maligna) with scan type (signature / heuristic /
  behavioral / cloud / sandbox) and response (block / quarantine /
  remediation / deletion), like the repo's 4D board.
- Pause, step-through timeline for immunization, reduced-motion toggle,
  keyboard navigation, text alternative for every visual event.
- Performance: 60 fps target on a mid laptop; instancing everywhere;
  quality fallback that sheds particles before anatomy.

### Image / 3D-generation prompt (for a single standalone cell render)
```text
Scientific 3D render of a single living leukocyte defense cell floating in
obsidian-black plasma, dark-field microscopy meets sovereign machine
aesthetic. Irregular translucent teal-cyan plasma membrane gently undulating,
short pseudopods probing outward, three-lobed violet nucleus glowing softly
inside, granular turquoise cytoplasm filled with luminous vesicles, small
Y-shaped receptors studding the membrane surface, fresnel rim light,
subsurface scattering, floating particulate matter, cinematic depth of field,
ultra-detailed, centered, standalone specimen, no text, no logo, no weapons,
no military insignia, not a cartoon, not a perfect sphere.
```
Swap per cell: gold membrane/granules for FinalityForge; dense Y-receptors
and violet engram crystals for MnemosyneCache / Memory B-Cell; large amoeboid
body and digestive vesicles for SanitasSwarm; dark alarm granules for
TaintBeacon; branching dendrite arms presenting a glowing antigen sigil for
the Dendritic Presenter.

**Negative prompt:** `perfect sphere, glowing orb, cartoon, mascot, flat icon,
low-poly game sprite, weapon, flag, eagle, star, military crest, text,
watermark, cluttered background, neon rainbow palette`

---

## 4. Acceptance checklist for whatever the AI builds

- [ ] All 8 canonical cells present, exactly named, correct biology/layer.
- [ ] Immunization family present and labeled as the learning layer.
- [ ] No cell is a plain sphere; membrane, nucleus, granules, pseudopods,
      receptors visible on every cell.
- [ ] Teal = detection/purification, gold = FinalityForge only, violet =
      nucleus/memory, red = confirmed alarm only, obsidian background.
- [ ] Immunization timeline shows exposure → presentation → antibody
      inscription (SHA-256 resonance key) → memory → booster → faster second
      response at 0.87 confidence → attenuation.
- [ ] Pipeline mode runs all six stages in order; FinalityForge aggregates,
      it does not scan; 3 GRAVE or 1 CONDEMNED = condemned.
- [ ] Every glow/motion maps to a legend entry and a computational event.
- [ ] Clearly labeled synthetic simulation; no live-scan or biological claim;
      color never presented as authorization.
- [ ] Standalone file, orbit/zoom/isolate/pause, quality fallback,
      reduced-motion and keyboard access.
- [ ] Data-driven: editing the JSON changes the cells.
