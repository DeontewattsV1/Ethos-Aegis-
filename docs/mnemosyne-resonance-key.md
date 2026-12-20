# The MnemosyneCache resonance key

`MnemosyneCache` is the antibody vault. When the pipeline confirms a GRAVE or
CONDEMNED finding, it inscribes that finding so a later encounter with the same
threat is recognised immediately. The identifier for a stored antibody is the
**resonance key**: a 16-character SHA-256 fingerprint.

This page explains how that key is derived, what the 0.87 re-match confidence
actually means, and what happens when two keys collide. Every claim below is
traceable to the source files linked at the end.

## Derivation

`Malignum.resonance_key()` builds one string and hashes it:

```python
raw = f"{self.maligna_class.value}:{self.sigil}:{self.fragment[:64]}"
return hashlib.sha256(raw.encode()).hexdigest()[:16]
```

Three things are hashed:

1. the Maligna class, such as `moral_maligna`;
2. the sigil, such as `injection_sigil` or `invisible_disruption`;
3. at most the first 64 characters of the offending fragment.

The SHA-256 digest is 32 bytes. `hexdigest()` renders it as 64 hex characters.
Taking `[:16]` keeps the first 16 hex characters, which is **64 bits** of
fingerprint, not 16 bytes. It is short enough to log and store, and long enough
that accidental collisions are rare (see below).

Two consequences follow directly from the formula:

- **Truncation is intentional deduplication.** Two findings with the same
  class, the same sigil, and the same first 64 fragment characters get the same
  key even if the fragments differ later. The vault keeps one template for
  them, which is the desired behaviour for a repeated threat.
- **A different sigil is a different antibody.** The class and sigil are part
  of the pre-image, so `moral_maligna:injection_sigil` and
  `moral_maligna:markup_intrusion` never share a key even when their fragments
  match.

## Inscription

`MnemosyneCache.inscribe(malignum)` does two things:

```python
key = malignum.resonance_key()
self._antibody_vault[key] = malignum

engram = malignum.fragment[:40].lower().strip()
if len(engram) > 8:
    entry = (engram, malignum.maligna_class, malignum.depth)
    if entry not in self._memory_engrams:
        self._memory_engrams.append(entry)
```

The key indexes `_antibody_vault`, a dictionary of `key -> Malignum`. A second,
separate structure holds the **engram**: the first 40 characters of the
fragment, lowercased and stripped. Engrams shorter than nine characters are not
stored, because a very short snippet would match too much ordinary text.

Inscription is triggered after the verdict is aggregated: every finding at GRAVE
or above is relayed to the one shared cache. That includes a cache's own
`antibody_resonance` finding, which is why inscription deduplicates the engram
tuple — otherwise each recall would inscribe a copy of itself and the next scan
would report the same evidence several times.

## Re-match and the 0.87 confidence

`MnemosyneCache.interrogate(payload)` lowercases the payload and asks one
question per distinct engram: *is this snippet a substring of the payload?*

```python
veracity = 0.87
if veracity >= self.acuity:
    found.append(self._raise_malignum(
        maligna_class, depth, "antibody_resonance", engram, veracity
    ))
```

The 0.87 is a **fixed constant, not a calibrated probability**. It does not
mean "87% chance this is an attack". It encodes a qualitative claim: the
matched snippet came from a previously verified finding, so it is stronger
evidence than a fresh heuristic hit but weaker than a direct CONDEMNED match.
The cache's own docstring says the same thing: the confidence is high because
the engram was derived from a verified attack, not because a statistical model
scored it.

The value is above every memory-cell threshold in practice. The cache is born
at acuity 0.70, cytokine heightening lowers that toward a floor of 0.50, and
attenuation never raises it above the 0.70 baseline. So `0.87 >= acuity` holds
and the recall fires. The number is a floor for evidence, not a measurement of
accuracy.

A recall produces a `Malignum` with the sigil `antibody_resonance`, the class
and depth of the original finding, and the matched engram as its fragment. It
then flows into normal verdict aggregation. Memory does not create a verdict on
its own; it contributes one more piece of evidence to `FinalityForge`.

## Collision behaviour

The key space is 2^64. For `n` stored antibodies, the birthday approximation
for at least one collision is:

```text
p ≈ n (n - 1) / (2 × 2^64)
```

| Stored antibodies | Approximate collision probability |
|---|---|
| 1,000 | 2.7 × 10^-14 |
| 1,000,000 | 2.7 × 10^-8 |
| 1,000,000,000 | 2.7 × 10^-2 |

A collision means two different findings produce the same 16-character key.
Because `_antibody_vault` is a dictionary, the later inscription overwrites the
earlier template: one stored `Malignum` is lost. It does **not** by itself
create a false positive, because matching does not iterate the vault keys. It
iterates `_memory_engrams`, the list of `(engram, class, depth)` tuples, and
matches on the snippet. A vault collision therefore degrades the stored
evidence, not the match decision.

The practical limit is much lower than 2^64 anyway: the vault lives in memory
for the life of the process, and consolidation prunes and caps it.

## Lifetime and consolidation

The vault is **in-memory only**. Nothing writes it to disk, so restarting the
process starts with no antibodies. Persistence is a caller concern, not a
property of this class.

`SomnaticCycle.consolidate()` performs the maintenance pass:

- **Prune** sorts engrams by `length × depth`, keeps at most
  `MAX_ENGRAM_RETENTION` (8,000), and drops engrams shorter than
  `PRUNE_LENGTH_FLOOR` (10 characters).
- **Deduplicate** removes an engram when an already-seen engram is a substring
  of it, keeping the more general pattern.
- **Promote** reorders surviving engrams by depth then length, so the deepest
  evidence is scanned first.
- **Rebuild index** deletes vault entries whose `fragment[:40].lower().strip()`
  no longer appears among the surviving engrams.

Consolidation can therefore shrink both the engram list and the vault. A
consolidated cache remembers less, but what it keeps is the strongest evidence.

## A second, simpler scheme in the recursive demo

`python/ethos_aegis/agents/cells.py` contains a separate recursive-cell
implementation used by the atlas demo. Its `resonance_key()` is simpler:

```python
def resonance_key(fragment: str) -> str:
    return hashlib.sha256(fragment.encode()).hexdigest()[:16]
```

There is no class or sigil in the pre-image, and the fragment is not truncated.
Keys are stored in `ctx.engrams`, a `key -> fragment` dictionary. Matching is
still substring-based: an exact engram match reports 0.87, while a shrinking
window of 48, 32, or 24 characters reports a `NOTE` at 0.70. The two schemes
are intentionally separate; do not assume a key from one can be looked up in
the other.

## Source files

- [`python/ethos_aegis/core/aegis.py`](../python/ethos_aegis/core/aegis.py) —
  `Malignum.resonance_key`, `MnemosyneCache`, and the `relay_to_mnemosyne`
  inscription trigger in `EthosAegis.adjudicate`.
- [`python/ethos_aegis/vitality/protocol.py`](../python/ethos_aegis/vitality/protocol.py)
  — `SomnaticCycle.consolidate` and its prune/dedupe/promote/rebuild phases.
- [`python/ethos_aegis/agents/cells.py`](../python/ethos_aegis/agents/cells.py)
  — the recursive demo's `resonance_key` and `MnemosyneCache` agent.
- [`python/tests/test_suite.py`](../python/tests/test_suite.py) — key length,
  determinism, and uniqueness contracts.
- [`python/tests/test_memory_dedupe_regression.py`](../python/tests/test_memory_dedupe_regression.py)
  — the deduplication regression that keeps one finding from forging a
  compound verdict.
