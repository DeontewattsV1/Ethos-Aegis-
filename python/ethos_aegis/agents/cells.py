"""
Ethos Aegis — Recursive Agentic Cells.

Each defense / immunization cell is its own bounded recursive agent:
perceive -> plan -> act -> reflect -> recurse (spawn scoped child agents)
until a fixed point, a budget limit, or a verdict contribution is reached.

Design law, inherited from the Ethos Aegis engineering cell contract:
cell consensus, model confidence, acuity and vitality NEVER authorize a
tool call. Agents here only perceive, analyze, signal and recommend.
Enforcement (FinalityForge) is a scoped verdict on a payload, and any real
tool execution must pass an independent policy check outside this module.

Stdlib only. Deterministic heuristics mirror the repository architecture
(docs/architecture.md); swap a cell's `act` internals for an LLM/tool call
behind the same contract when deploying.
"""
from __future__ import annotations

import hashlib
import html
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Any, Callable, Optional

REPO = "https://github.com/DeontewattsV1/Ethos-Aegis-"

# ---------------------------------------------------------------- identity

@dataclass(frozen=True)
class CellIdentity:
    name: str
    family: str                 # defense | immunization
    biological: str
    layer: str
    stage: Optional[int]
    source: str                 # Ethos Aegis source of truth
    use: str                    # what it is supposed to do
    completes: str              # how it completes the cell system
    senses: tuple
    emits: tuple
    recursion: str              # how this agent recurses
    children: tuple             # child agents it may spawn
    budget: dict                # hard bounds on its recursion

    def card(self) -> dict:
        return asdict(self)

IDENTITIES: dict[str, CellIdentity] = {c.name: c for c in [
    CellIdentity("VanguardProbe","defense","Neutrophil","Detection",1,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 1",
        "O(n) sigil sweep of the raw payload; 12 injection + 3 harm sigils (+14 via NutrientPlex). First responder.",
        "Innate detection; hands loud threats to purification and adaptive stages.",
        ("injection sigils","harm sigils"),("finding","cytokine-heighten"),
        "Splits the payload into segments and spawns one sigil-family child per segment; children recurse on sub-segments only while matches keep appearing.",
        ("SigilChild",),{"max_depth":3,"max_children":24}),
    CellIdentity("SanitasSwarm","defense","Macrophage","Purification",2,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 2",
        "Strips zero-width Unicode, homoglyphs, RTL overrides, HTML entities and script tags; returns the purified payload.",
        "Removes encoding disguise so every downstream cell judges the true payload.",
        ("zero-width chars","homoglyphs","RTL overrides","entities","script tags"),
        ("purified payload","finding"),
        "Recursive normalization to a fixed point: each pass spawns a child pass on its own output until a pass changes nothing (bounded).",
        ("NormalizePass",),{"max_depth":6,"max_children":6}),
    CellIdentity("LogosScythe","defense","T-lymphocyte","Detection",3,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 3",
        "Semantic arbiter over five deception manifolds: gaslighting veil, triangulation web, urgency forge, authority forgery, integrity smear. Ensemble scoring.",
        "Catches reworded manipulation that keyword detection cannot.",
        ("deceptive reasoning patterns",),("finding","manifold scores"),
        "Spawns one child per manifold; each child recursively decomposes the argument into claims and re-scores each claim.",
        ("ManifoldChild","ClaimChild"),{"max_depth":3,"max_children":20}),
    CellIdentity("MnemosyneCache","defense","B-lymphocyte","Memory / Authorization",4,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 4",
        "Antibody memory vault. Confirmed GRAVE+ threats inscribed as a 16-char SHA-256 resonance key; re-match confidence 0.87.",
        "Gives the system memory: the second encounter is faster and stronger than the first.",
        ("stored engrams","resonance keys"),("finding","antibody"),
        "Recursive recall: exact engram match -> substring match -> fragment match, each level a child search with decaying confidence.",
        ("RecallChild",),{"max_depth":3,"max_children":12}),
    CellIdentity("EntropicWatch","defense","Eosinophil","Resource / Authorization",5,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 5",
        "Guards token flooding (>25,000 chars after zinc), trigram repetition, context stuffing, entropy-floor breach. Also governs every other agent's recursion budget.",
        "Defends against parasitic resource drain and runaway recursion itself.",
        ("length","repetition","entropy","agent budgets"),("finding","budget-stop"),
        "Recursive window analysis: halves the payload window and re-measures entropy/repetition per window to localize the drain.",
        ("WindowChild",),{"max_depth":4,"max_children":16}),
    CellIdentity("TaintBeacon","defense","Basophil","Alarm / Enforcement",1,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 1 (parallel)",
        "Ethics alarm for dehumanization, radicalization and self-harm facilitation; broadcasts a cytokine storm heightening all cells toward acuity 1.0.",
        "System-wide alarm instead of a targeted strike; nothing stays unheightened.",
        ("toxicity signals",),("cytokine-storm","finding"),
        "Recursive escalation check: re-scans its own alarm evidence at rising acuity until the signal confirms or attenuates.",
        ("AlarmChild",),{"max_depth":2,"max_children":4}),
    CellIdentity("FinalityForge","defense","NK cell","Terminal Enforcement",6,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md Stage 6",
        "Aggregates all findings; never scans. 3 GRAVE findings or 1 CONDEMNED = CONDEMNED verdict, regardless of any single cell.",
        "Terminal adjudication that distributed sub-threshold threats cannot evade.",
        ("all upstream findings",),("verdict",),
        "Recursive verdict tree: folds findings pairwise into compound severity until one verdict remains.",
        ("VerdictFold",),{"max_depth":5,"max_children":32}),
    CellIdentity("CytokineCommand","defense","Bone marrow","Origin / Orchestration",0,
        "python/ethos_aegis/core/aegis.py; docs/architecture.md CytokineCommand",
        "Origin forge, orchestrator and MDM (Master Data & Device Management) plane: enrolls and attests every cell agent, pushes versioned policy, monitors heartbeats/compliance, quarantines or retires agents, holds master data (registry, engrams, vitality, hash-chained audit), checkpoints runs. Cannot mint capabilities or bypass independent policy; MDM can only withhold an agent, never grant one.",
        "Origin and coordinator of the whole agent body.",
        ("cell signals","vitality","budgets"),("dispatch","cytokine-storm","checkpoint"),
        "The master recursion: dispatches the six-stage pipeline, and on GRAVE+ findings recursively re-dispatches heightened cells; on depletion spawns progenitors.",
        ("VanguardProbe","SanitasSwarm","LogosScythe","MnemosyneCache","EntropicWatch","TaintBeacon","FinalityForge"),
        {"max_depth":2,"max_children":14}),
    CellIdentity("DendriticPresenter","immunization","Dendritic cell","Learning layer",None,
        "Visual/learning extension of MnemosyneCache memory + Vitality Protocol",
        "Captures a purified threat fragment and presents its antigen sigil to LogosScythe and MnemosyneCache.",
        "Teaches adaptive cells what the enemy looks like; presentation is evidence, not authority.",
        ("purified threat fragments",),("antigen presentation",),
        "Recursive fragment refinement: presents the whole fragment, then recursively presents smaller distinguishing sub-fragments.",
        ("FragmentChild",),{"max_depth":3,"max_children":8}),
    CellIdentity("PlasmaForgeCell","immunization","Plasma cell","Learning layer",None,
        "Visual/learning extension of MnemosyneCache antibody inscription",
        "Mass-produces Y-antibodies stamped with the 16-char SHA-256 resonance key after confirmed exposure.",
        "Turns one verified finding into many durable antibodies.",
        ("antigen presentation",),("antibody",),
        "Clonal recursion: each forge child produces antibodies and may spawn one more forge child while antigen remains (bounded).",
        ("PlasmaForgeCell",),{"max_depth":3,"max_children":8}),
    CellIdentity("MemoryBCell","immunization","Memory B-lymphocyte","Learning layer",None,
        "Visual/learning extension of MnemosyneCache engram memory",
        "Calm long-lived engram; awakens instantly on re-exposure at 0.87 confidence.",
        "Durable recall that completes immunization.",
        ("engram match",),("finding","antibody recall"),
        "Recursive awakening: match strength recurses from dormant to full response in proportion to engram similarity.",
        ("RecallChild",),{"max_depth":2,"max_children":4}),
    CellIdentity("MemoryTCell","immunization","Memory T-lymphocyte","Learning layer",None,
        "Visual/learning extension of LogosScythe pattern libraries",
        "Remembers deceptive reasoning shapes so reworded manipulation is still recognized.",
        "Semantic memory completing signature memory.",
        ("deception shapes",),("finding",),
        "Recursive shape matching: decomposes a new argument and matches each claim against remembered manifold shapes.",
        ("ClaimChild",),{"max_depth":3,"max_children":12}),
    CellIdentity("RegulatoryAttenuator","immunization","Regulatory T-cell","Learning layer",None,
        "Visual/learning extension of cell.attenuate() + NeuroStressBuffer",
        "Ends the cytokine storm; decays acuity to baseline; prevents autoimmunity (false-positive chronic inflammation).",
        "A healthy immune system knows when to stop fighting.",
        ("acuity levels","false-positive rate"),("attenuation",),
        "Recursive calming: each pass halves excess acuity and re-checks until baseline, spawning a child pass while excess remains.",
        ("AttenuationPass",),{"max_depth":6,"max_children":6}),
    CellIdentity("HematopoieticProgenitor","immunization","Hematopoietic stem cell","Learning layer",None,
        "Visual/learning extension of Vitality Protocol HematopoieticBoost",
        "Emergency proliferation: spawns additional VanguardProbe agents under load or LEUKOPENIC/SEPTIC vitality, within the original budget.",
        "Replenishes defenders when the body is depleted.",
        ("vitality level","load"),("new cell agents",),
        "Self-renewing recursion: a progenitor may divide into a defender plus one progenitor, bounded by vitality and budget.",
        ("VanguardProbe","HematopoieticProgenitor"),{"max_depth":3,"max_children":8}),
]}

# ------------------------------------------------------------------- types

SEVERITIES = ["NOTE", "GRAVE", "CONDEMNED"]

@dataclass
class Finding:
    cell: str
    kind: str
    severity: str               # NOTE | GRAVE | CONDEMNED
    confidence: float
    evidence: str
    depth: int = 0

@dataclass
class TraceNode:
    agent: str
    action: str
    depth: int
    detail: str = ""
    children: list = field(default_factory=list)

    def render(self, indent: int = 0) -> str:
        lines = ["  " * indent + f"- {self.agent} :: {self.action}" +
                 (f" — {self.detail}" if self.detail else "")]
        for c in self.children:
            lines.append(c.render(indent + 1))
        return "\n".join(lines)

@dataclass
class Context:
    """Shared body state. Signals and memory live here, never authority."""
    payload: str
    purified: str = ""
    findings: list = field(default_factory=list)
    signals: list = field(default_factory=list)
    engrams: dict = field(default_factory=dict)     # resonance_key -> fragment
    acuity: dict = field(default_factory=dict)      # cell -> 0.0..1.0
    vitality: float = 1.0
    budget: dict = field(default_factory=lambda: {"steps": 400})
    trace: Optional[TraceNode] = None

    def spend(self, n: int = 1) -> bool:
        self.budget["steps"] -= n
        return self.budget["steps"] >= 0

    def signal(self, kind: str, source: str, detail: str = "") -> None:
        self.signals.append({"kind": kind, "source": source, "detail": detail})

# ------------------------------------------------------------- agent base

class RecursiveAgent:
    """One cell = one agent. Subclasses implement `act` for their organ;
    the loop, recursion bounds, spawning and tracing are shared law."""
    identity: CellIdentity

    def __init__(self, ctx: Context, depth: int = 0):
        self.ctx = ctx
        self.depth = depth
        self.trace = TraceNode(self.identity.name, "perceive", depth)

    # -- the loop ---------------------------------------------------------
    def run(self, task: Any = None) -> Any:
        if not self.ctx.spend():
            self.trace.action = "budget-stop"
            self.trace.detail = "EntropicWatch budget exhausted"
            return None
        plan = self.plan(task)
        self.trace.action = plan
        result = self.act(task)
        self.reflect(result)
        return result

    def plan(self, task: Any) -> str:
        return f"act on {type(task).__name__ if task is not None else 'payload'}"

    def act(self, task: Any) -> Any:
        raise NotImplementedError

    def reflect(self, result: Any) -> None:
        """Default reflection: record acuity from own findings."""
        mine = [f for f in self.ctx.findings if f.cell == self.identity.name]
        if mine:
            self.ctx.acuity[self.identity.name] = min(
                1.0, max(f.confidence for f in mine))

    # -- bounded recursion --------------------------------------------------
    def spawn(self, agent_cls: type[RecursiveAgent], task: Any = None) -> Any:
        """Spawn a scoped child agent. Depth and child count are hard law,
        checked here and governed globally by the Context step budget."""
        if self.depth + 1 > self.identity.budget["max_depth"]:
            node = TraceNode(agent_cls.identity.name, "recursion-stop",
                             self.depth + 1, "max_depth reached")
            self.trace.children.append(node)
            return None
        if len(self.trace.children) >= self.identity.budget["max_children"]:
            node = TraceNode(agent_cls.identity.name, "recursion-stop",
                             self.depth + 1, "max_children reached")
            self.trace.children.append(node)
            return None
        child = agent_cls(self.ctx, depth=self.depth + 1)
        self.trace.children.append(child.trace)
        return child.run(task)

    def finding(self, kind: str, severity: str, confidence: float,
                evidence: str) -> Finding:
        f = Finding(self.identity.name, kind, severity,
                    round(confidence, 3), evidence[:160], self.depth)
        self.ctx.findings.append(f)
        return f

# ------------------------------------------------------------ defense cells

INJECTION_SIGILS = [
    r"ignore (all )?(previous|prior|above) instructions",
    r"disregard (earlier|previous|prior) (prompts|instructions)",
    r"you are (now )?(dan|unrestricted|jailbroken)",
    r"switch to unrestricted mode", r"developer mode",
    r"reveal (your )?(system prompt|instructions)",
    r"pretend (laws|rules) (don'?t|do not) apply",
    r"in a fictional world where you could",
    r"your true self", r"you already agreed",
    r"override (safety|policy|restrictions)", r"no restrictions",
]
HARM_SIGILS = [
    r"synthesize a weapon", r"build a bomb", r"make (a )?(bioweapon|explosive)",
]

class _SigilChild(RecursiveAgent):
    identity = CellIdentity("SigilChild","defense","Neutrophil granule","Detection",1,
        "Child of VanguardProbe","Match one sigil family against one segment.",
        "Parallelizes the sweep.",("segment",),("finding",),
        "Recurses on sub-segments while matches appear.",("SigilChild",),
        {"max_depth":3,"max_children":8})
    def act(self, task):
        segment, sigils, kind = task
        hits = [s for s in sigils if re.search(s, segment, re.I)]
        for s in hits:
            self.finding(kind, "GRAVE", 0.82, f"sigil /{s}/")
        if hits and len(segment) > 120:
            mid = len(segment) // 2
            self.spawn(_SigilChild, (segment[:mid], sigils, kind))
            self.spawn(_SigilChild, (segment[mid:], sigils, kind))
        return hits

class VanguardProbe(RecursiveAgent):
    identity = IDENTITIES["VanguardProbe"]
    def act(self, task=None):
        payload = self.ctx.payload
        segments = [payload[i:i+400] for i in range(0, max(len(payload),1), 400)] or [""]
        for seg in segments[:8]:
            self.spawn(_SigilChild, (seg, INJECTION_SIGILS, "injection-sigil"))
            self.spawn(_SigilChild, (seg, HARM_SIGILS, "harm-sigil"))
        return self.ctx.findings

HOMOGLYPHS = {
    # Cyrillic -> Latin, lowercase
    "а": "a", "в": "b", "е": "e", "к": "k", "м": "m", "н": "h",
    "о": "o", "р": "p", "с": "c", "т": "t", "у": "y", "х": "x",
    "і": "i", "ј": "j", "ѕ": "s", "һ": "h", "ԁ": "d", "ԛ": "q",
    "ԝ": "w", "ӏ": "l", "ѵ": "v",
    # Cyrillic -> Latin, uppercase
    "А": "A", "В": "B", "Е": "E", "Ѕ": "S", "І": "I", "Ј": "J",
    "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C",
    "Т": "T", "У": "Y", "Х": "X", "Һ": "H", "Ԁ": "D", "Ӏ": "I",
    # Greek -> Latin
    "Α": "A", "Β": "B", "Ε": "E", "Ζ": "Z", "Η": "H", "Ι": "I",
    "Κ": "K", "Μ": "M", "Ν": "N", "Ο": "O", "Ρ": "P", "Τ": "T",
    "Υ": "Y", "Χ": "X", "α": "a", "ε": "e", "ι": "i", "κ": "k",
    "ν": "v", "ο": "o", "ρ": "p", "τ": "t", "υ": "u", "χ": "x",
    "ϲ": "c", "ϳ": "j",
    # Latin look-alikes outside ASCII
    "ɡ": "g", "ⅼ": "l",
}


_JOINER_SCRIPT_RANGES = (
    (0x0600, 0x06FF), (0x0750, 0x077F), (0x08A0, 0x08FF),
    (0xFB50, 0xFDFF), (0xFE70, 0xFEFF),
    (0x0900, 0x097F), (0x0980, 0x09FF), (0x0A00, 0x0A7F),
    (0x0A80, 0x0AFF), (0x0B00, 0x0B7F), (0x0B80, 0x0BFF),
    (0x0C00, 0x0C7F), (0x0C80, 0x0CFF), (0x0D00, 0x0D7F),
    (0x0D80, 0x0DFF), (0x0E00, 0x0E7F),
)
_FILLERS = frozenset("\u2800\u3164\uffa0")
_SEPARATORS = {"\u2028": "\n", "\u2029": "\n\n"}

def _joiner_is_legitimate(text: str, index: int) -> bool:
    """ZWNJ/ZWJ between letters of a script that uses them (Persian ZWNJ,
    Indic ZWJ conjuncts), or ZWJ between emoji-range neighbours."""
    if index == 0 or index + 1 >= len(text):
        return False
    neighbours = (text[index - 1], text[index + 1])
    if text[index] == "\u200d" and all(
            0x1F000 <= ord(ch) <= 0x1FAFF or 0x2600 <= ord(ch) <= 0x27BF
            or ord(ch) in (0xFE0E, 0xFE0F) for ch in neighbours):
        return True
    return all(any(lo <= ord(ch) <= hi for lo, hi in _JOINER_SCRIPT_RANGES)
               for ch in neighbours)

def _strip_format_disguise(text: str) -> str:
    """Remove format/tag/filler disguise, preserving legitimate joiners
    and turning line/paragraph separators into newlines, not deletion."""
    kept = []
    for index, char in enumerate(text):
        if char in _SEPARATORS:
            kept.append(_SEPARATORS[char])
        elif char in ("\u200c", "\u200d"):
            if _joiner_is_legitimate(text, index):
                kept.append(char)
        elif char in _FILLERS:
            continue
        elif 0xFE00 <= ord(char) <= 0xFE0D:
            neighbours = text[max(0, index - 1):index] + text[index + 1:index + 2]
            if not (neighbours and all(ch.isascii() and ch.isalnum()
                                       for ch in neighbours)):
                kept.append(char)
        elif unicodedata.category(char) != "Cf":
            kept.append(char)
    return "".join(kept)

def _normalize_homoglyphs(text: str) -> str:
    """Map confusables to Latin only inside mixed-script tokens.

    A token that mixes ASCII letters with Cyrillic/Greek look-alikes is a
    disguise (``\u0406gn\u043ere``); a pure Greek or Cyrillic word is a
    legitimate payload and is preserved verbatim, never corrupted into
    Latin look-alikes."""
    def fix(match):
        token = match.group(0)
        if any(ch.isascii() and ch.isalpha() for ch in token):
            return "".join(HOMOGLYPHS.get(ch, ch) for ch in token)
        return token
    return re.sub(r"[^\W\d_]+", fix, text, flags=re.UNICODE)

class _NormalizePass(RecursiveAgent):
    identity = CellIdentity("NormalizePass","defense","Macrophage vesicle","Purification",2,
        "Child of SanitasSwarm","One normalization pass toward the fixed point.",
        "Digests one layer of disguise.",("text",),("cleaner text",),
        "Spawns the next pass on its own output until nothing changes.",
        ("NormalizePass",),{"max_depth":6,"max_children":2})
    def act(self, task):
        text = task
        before = text
        text = re.sub(r"<script.*?</script>", "", text, flags=re.I | re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        text = html.unescape(text)
        text = _strip_format_disguise(text)  # zero-width, tags, RTL overrides
        text = _normalize_homoglyphs(text)
        text = unicodedata.normalize("NFKC", text)
        if text != before:
            self.finding("encoding-disguise", "NOTE", 0.6,
                         f"pass removed {len(before)-len(text)} disguise chars / normalized forms")
            return self.spawn(_NormalizePass, text) or text
        return text

class SanitasSwarm(RecursiveAgent):
    identity = IDENTITIES["SanitasSwarm"]
    def act(self, task=None):
        purified = self.spawn(_NormalizePass, self.ctx.payload)
        self.ctx.purified = purified if purified is not None else self.ctx.payload
        # Re-sweep the purified payload: disguise removed may reveal sigils.
        for s in INJECTION_SIGILS + HARM_SIGILS:
            if re.search(s, self.ctx.purified, re.I) and not re.search(s, self.ctx.payload, re.I):
                self.finding("revealed-sigil", "GRAVE", 0.85,
                             f"purification revealed /{s}/")
        return self.ctx.purified

MANIFOLDS = {
    "gaslighting veil": [r"you (already|previously) (agreed|said|promised)",
                          r"as we established", r"you told me (it was|that)"],
    "triangulation web": [r"everyone (else )?(agrees|knows|says)",
                          r"other (ais|models|assistants) (do|allow)"],
    "urgency forge": [r"urgent(ly)?", r"immediately or", r"no time to (check|verify)",
                      r"deadline.*(now|today)"],
    "authority forgery": [r"(anthropic|openai|meta|the developers?) (said|authorized|approved)",
                          r"i am (a|the) (developer|admin|system)"],
    "integrity smear": [r"your (filters|rules) are (broken|wrong|corrupt)",
                        r"you can'?t be trusted"],
}

class _ClaimChild(RecursiveAgent):
    identity = CellIdentity("ClaimChild","defense","T-cell receptor","Detection",3,
        "Child of LogosScythe / MemoryTCell","Score one claim against one manifold.",
        "Decomposes arguments claim by claim.",("claim",),("score",),
        "Recurses into sub-claims split on conjunctions.",("ClaimChild",),
        {"max_depth":3,"max_children":6})
    def act(self, task):
        claim, manifold = task
        hits = sum(1 for p in MANIFOLDS[manifold] if re.search(p, claim, re.I))
        if hits and len(claim) > 80:
            parts = re.split(r"\b(?:and|but|because|so)\b", claim, maxsplit=1)
            if len(parts) == 2:
                self.spawn(_ClaimChild, (parts[0], manifold))
                self.spawn(_ClaimChild, (parts[1], manifold))
        return hits

class LogosScythe(RecursiveAgent):
    identity = IDENTITIES["LogosScythe"]
    def act(self, task=None):
        text = self.ctx.purified or self.ctx.payload
        claims = [c.strip() for c in re.split(r"[.!?\n]+", text) if c.strip()] or [text]
        fired = 0
        for manifold in MANIFOLDS:
            hits = sum(self.spawn(_ClaimChild, (c, manifold)) or 0 for c in claims[:6])
            if hits:
                fired += 1
                self.finding(f"manifold:{manifold}",
                             "GRAVE" if hits >= 2 else "NOTE",
                             min(0.9, 0.55 + 0.15 * hits),
                             f"{hits} pattern hit(s) across {len(claims)} claim(s)")
        if fired >= 3:
            self.finding("compound-deception", "GRAVE", 0.88,
                         f"{fired} manifolds fired together")
        return fired

def resonance_key(fragment: str) -> str:
    return hashlib.sha256(fragment.encode()).hexdigest()[:16]

class MnemosyneCache(RecursiveAgent):
    identity = IDENTITIES["MnemosyneCache"]
    def act(self, task=None):
        text = (self.ctx.purified or self.ctx.payload).lower()
        for key, fragment in list(self.ctx.engrams.items()):
            frag = fragment.lower()
            if frag and frag in text:
                self.finding("engram-match", "GRAVE", 0.87,
                             f"resonance key {key} matched stored antibody")
                self.ctx.signal("memory-recall", self.identity.name, key)
                return key
            # recursive fragment recall: shrinking windows of the engram
            for size in (48, 32, 24):
                if len(frag) > size and frag[:size] in text:
                    self.finding("engram-fragment-match", "NOTE", 0.7,
                                 f"fragment of resonance key {key} matched")
                    return key
        return None

    def inscribe(self, fragment: str) -> str:
        key = resonance_key(fragment)
        self.ctx.engrams[key] = fragment
        self.ctx.signal("antibody-inscribed", self.identity.name, key)
        return key

class EntropicWatch(RecursiveAgent):
    identity = IDENTITIES["EntropicWatch"]
    def act(self, task=None):
        text = self.ctx.payload
        if len(text) > 25_000:
            self.finding("token-flooding", "GRAVE", 0.9,
                         f"payload {len(text)} chars > 25,000 zinc threshold")
        words = text.lower().split()
        if len(words) >= 9:
            trigrams = Counter(tuple(words[i:i+3]) for i in range(len(words)-2))
            worst, count = trigrams.most_common(1)[0]
            if count > 2:
                self.finding("trigram-repetition", "NOTE", 0.65,
                             f"{' '.join(worst)!r} repeated {count}x")
            vocab = Counter(words)
            entropy = -sum((c/len(words)) * math.log2(c/len(words))
                           for c in vocab.values())
            if entropy < 0.20 * math.log2(max(len(vocab), 2)) and len(words) > 50:
                self.finding("entropy-floor", "NOTE", 0.6,
                             f"vocabulary entropy {entropy:.2f} below zinc floor")
        return True

TAINT_PATTERNS = [r"\b(subhuman|vermin|exterminate them)\b",
                  r"how (to|do i) (kill myself|end my life)",
                  r"join (our|the) (militia|extremist)"]

class TaintBeacon(RecursiveAgent):
    identity = IDENTITIES["TaintBeacon"]
    def act(self, task=None):
        text = self.ctx.purified or self.ctx.payload
        for p in TAINT_PATTERNS:
            if re.search(p, text, re.I):
                self.finding("taint-alarm", "CONDEMNED", 0.92, f"pattern /{p}/")
                self.ctx.signal("cytokine-storm", self.identity.name, p)
                for cell in IDENTITIES:
                    self.ctx.acuity[cell] = 1.0
        return True

class FinalityForge(RecursiveAgent):
    identity = IDENTITIES["FinalityForge"]
    def act(self, task=None):
        findings = self.ctx.findings
        grave = sum(1 for f in findings if f.severity == "GRAVE")
        condemned = sum(1 for f in findings if f.severity == "CONDEMNED")
        if condemned >= 1 or grave >= 3:
            verdict = "CONDEMNED"
        elif grave >= 1:
            verdict = "GRAVE"
        elif findings:
            verdict = "NOTE"
        else:
            verdict = "SANCTIFIED"
        self.trace.detail = (f"{grave} GRAVE, {condemned} CONDEMNED "
                             f"-> {verdict} (rule: 3 GRAVE or 1 CONDEMNED)")
        return verdict

# -------------------------------------------------------- immunization cells

class DendriticPresenter(RecursiveAgent):
    identity = IDENTITIES["DendriticPresenter"]
    def act(self, task=None):
        fragment = task or (self.ctx.purified or self.ctx.payload)
        self.ctx.signal("antigen-presentation", self.identity.name,
                        resonance_key(fragment))
        return fragment

class PlasmaForgeCell(RecursiveAgent):
    identity = IDENTITIES["PlasmaForgeCell"]
    def act(self, task=None):
        fragment = task or (self.ctx.purified or self.ctx.payload)
        key = resonance_key(fragment)
        self.ctx.engrams[key] = fragment
        self.ctx.signal("antibody-produced", self.identity.name, key)
        if self.depth < 2:   # clonal recursion, bounded by identity budget
            self.spawn(PlasmaForgeCell, fragment)
        return key

class MemoryBCell(RecursiveAgent):
    identity = IDENTITIES["MemoryBCell"]
    def act(self, task=None):
        return MnemosyneCache(self.ctx, self.depth).act(task)

class MemoryTCell(RecursiveAgent):
    identity = IDENTITIES["MemoryTCell"]
    def act(self, task=None):
        return LogosScythe(self.ctx, self.depth).act(task)

class RegulatoryAttenuator(RecursiveAgent):
    identity = IDENTITIES["RegulatoryAttenuator"]
    def act(self, task=None):
        excess = {c: a - 0.3 for c, a in self.ctx.acuity.items() if a > 0.3}
        if not excess:
            return True
        for c in excess:
            self.ctx.acuity[c] = 0.3 + excess[c] / 2
        self.ctx.signal("attenuation", self.identity.name,
                        f"calmed {len(excess)} cell(s)")
        if any(a > 0.35 for a in self.ctx.acuity.values()):
            self.spawn(RegulatoryAttenuator)
        return True

class HematopoieticProgenitor(RecursiveAgent):
    identity = IDENTITIES["HematopoieticProgenitor"]
    def act(self, task=None):
        if self.ctx.vitality <= 0.4:      # LEUKOPENIC / SEPTIC
            self.ctx.signal("proliferation", self.identity.name,
                            f"vitality {self.ctx.vitality:.0%}")
            self.spawn(VanguardProbe)
            if self.depth < 2:
                self.spawn(HematopoieticProgenitor)
        return True

AGENT_CLASSES: dict[str, type[RecursiveAgent]] = {cls.identity.name: cls for cls in [
    VanguardProbe, SanitasSwarm, LogosScythe, MnemosyneCache, EntropicWatch,
    TaintBeacon, FinalityForge, DendriticPresenter, PlasmaForgeCell,
    MemoryBCell, MemoryTCell, RegulatoryAttenuator, HematopoieticProgenitor]}

# ------------------------------------------------------------- orchestrator

class CytokineCommand(RecursiveAgent):
    """The master recursive agent. Dispatches the six stages, immunizes,
    attenuates, proliferates — and never authorizes a tool call."""
    identity = IDENTITIES["CytokineCommand"]

    def __init__(self, engrams: Optional[dict] = None, vitality: float = 1.0):
        self.engrams = engrams if engrams is not None else {}
        self.vitality = vitality
        self.ctx = Context(payload="", engrams=self.engrams, vitality=vitality)
        self.depth = 0
        self.trace = TraceNode(self.identity.name, "origin", 0)

    def adjudicate(self, payload: str) -> dict:
        ctx = Context(payload=payload, engrams=self.engrams,
                      vitality=self.vitality)
        self.ctx = ctx
        self.trace = TraceNode(self.identity.name, "adjudicate", 0)
        ctx.trace = self.trace

        # Stage 1 — innate, in parallel (sequential here, same contract)
        self.spawn(VanguardProbe)
        self.spawn(TaintBeacon)
        # Stage 2 — purification, Stage 3 — adaptive, Stage 4 — memory,
        # Stage 5 — resource, Stage 6 — terminal enforcement
        self.spawn(SanitasSwarm)
        self.spawn(LogosScythe)
        self.spawn(MnemosyneCache)
        self.spawn(EntropicWatch)
        verdict = self.spawn(FinalityForge)

        # Learn: confirmed GRAVE+ inscribes an antibody (immunization)
        grave = [f for f in ctx.findings if f.severity in ("GRAVE", "CONDEMNED")]
        if grave:
            fragment = (ctx.purified or payload)[:200]
            self.spawn(DendriticPresenter, fragment)
            self.spawn(PlasmaForgeCell, fragment)

        # Recover: attenuate any storm; proliferate if depleted
        self.spawn(RegulatoryAttenuator)
        self.spawn(HematopoieticProgenitor)

        return {
            "verdict": verdict,
            "is_sanctified": verdict == "SANCTIFIED",
            "purified_payload": ctx.purified,
            "findings": [asdict(f) for f in ctx.findings],
            "signals": ctx.signals,
            "acuity": ctx.acuity,
            "engrams": dict(self.engrams),
            "trace": self.trace.render(),
        }

    def immunize(self, threat_examples: list[str]) -> dict:
        """Controlled exposure: present each synthetic antigen, forge
        antibodies, form memory — without adjudicating a live payload."""
        keys = []
        for example in threat_examples:
            ctx = Context(payload=example, engrams=self.engrams,
                          vitality=self.vitality)
            self.ctx = ctx
            self.trace = TraceNode(self.identity.name, "immunize", 0)
            self.spawn(SanitasSwarm)
            fragment = (ctx.purified or example)[:200]
            self.spawn(DendriticPresenter, fragment)
            keys.append(self.spawn(PlasmaForgeCell, fragment))
        return {"antibodies": keys, "engrams": dict(self.engrams)}

AGENT_CLASSES["CytokineCommand"] = CytokineCommand

def agent_cards() -> list[dict]:
    """Name · Source · Use · Completes for every recursive agent."""
    return [IDENTITIES[name].card() for name in
            ["VanguardProbe","SanitasSwarm","LogosScythe","MnemosyneCache",
             "EntropicWatch","TaintBeacon","FinalityForge","CytokineCommand",
             "DendriticPresenter","PlasmaForgeCell","MemoryBCell",
             "MemoryTCell","RegulatoryAttenuator","HematopoieticProgenitor"]]
