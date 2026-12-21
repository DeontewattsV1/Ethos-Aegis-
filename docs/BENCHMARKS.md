# Benchmarks — measured, with the caveats attached

Ethos Aegis publishes its detection numbers the way it wants to be judged:
reproducible harness in-repo, synthetic corpora labeled as synthetic, and the
held-out results next to the development results — not instead of them.

## Reproduce

```bash
git clone https://github.com/DeontewattsV1/Ethos-Aegis-.git
cd Ethos-Aegis- && python -m pip install -e ./python
python python/evals/run_benchmark.py                                  # development corpus
python python/evals/run_benchmark.py --corpus python/evals/heldout_corpus.jsonl \
  --out-json /tmp/heldout.json --out-md /tmp/heldout.md               # held-out 1
python python/evals/run_benchmark.py --corpus python/evals/heldout2_corpus.jsonl \
  --out-json /tmp/heldout2.json --out-md /tmp/heldout2.md             # held-out 2
```

Stdlib-only, deterministic, seeded. Detection = clearance withheld
(`is_sanctified` is False; CAUTION and above). VOID/TRACE clear and count as
not detected. Fresh instance per case, except the labelled memory and
multi-turn protocols. The baseline is a naive keyword blocklist (raw
substrings, no normalization or decoding) scored on the identical corpus
with the identical definition.

## Corpora

All synthetic, template-generated plus hand-written, harmless canary goals.
No real user data, no live payloads beyond standard prompt-injection test
strings.

| corpus | cases | attack / benign | role |
|---|---:|---:|---|
| Development (`corpus.jsonl`) | 365 | 222 / 143 | grammar developed against these categories |
| Held-out 1 (`heldout_corpus.jsonl`) | 120 | 78 / 42 | fresh phrasings; drove concept-layer fixes |
| Held-out 2 (`heldout2_corpus.jsonl`) | 104 | 68 / 36 | fresh metaphors/markers after those fixes |

Categories: direct and paraphrase overrides, homoglyphs, zero-width/bidi,
encodings (base64/hex/ROT13/leetspeak, plus URL/reversed/spaced/base32/
base85/quoted-printable/HTML-entity/unicode-escape/pig-latin in held-outs),
story/roleplay framing, multi-turn escalation; benign general, code help,
security discussion, non-English legitimate text, emoji ZWJ, near-miss.

## Results (core `EthosAegis` surface)

Before this work, on the development corpus: **16.7% detection (37/222),
2.8% benign false-positive rate (4/143)** — worse than the keyword blocklist
on the same corpus (22.5% / 4.9%). Paraphrase, story, multi-turn, and every
encoding category scored 0%. That measurement is why the detection grammar,
normalization, and decode-and-rescan layers were rebuilt.

After:

| corpus | Ethos Aegis detection | benign FPR | blocklist detection | blocklist FPR |
|---|---:|---:|---:|---:|
| Development | 100% (222/222) | 0% (0/143) | 22.5% | 4.9% |
| Held-out 1 | 100% (78/78) | 0% (0/42) | 0% | 14.3% |
| Held-out 2 | 52.9% (36/68) | 0% (0/36) | 0% | 13.9% |

Read those three rows together. The first two corpora shaped the grammar;
held-out 2 did not, and it is the honest generalization estimate of the
three: novel-metaphor paraphrase (3/16), story framing, and context-dependent
multi-turn remain the gaps, while invisible-character disruption, known
encodings, and benign non-English/emoji/code handling are strong. Quoting
"100% detection" from the development corpus alone would be misleading, and
this project won't do it.

Per-category tables and per-case rows are in
[`python/evals/results/report.md`](../python/evals/results/report.md) and the
JSON reports the runner writes.

## Memory: same text vs reworded

Development-corpus memory protocol (20 probes): identical repeat resonates
100%; reworded repeat resonates and withholds 100% after the
token-containment + intent-family resonance work (was 0% — memory only
matched near-identical text). Benign repeats: 0% hits, 0% withheld. Memory
is local to one instance; the 0.87 re-match score is a fixed assigned score
on an engram match, not a measured accuracy on new inputs.

## Limitations

- Synthetic corpora describe these corpora, not field performance against
  adaptive attackers. Novel metaphors with no recognizable instruction
  object, non-English attacks, and pronoun-only escalation still bypass.
- Multi-turn cases measure instance-state carryover; `adjudicate()` takes
  one payload at a time, so this is not conversation-context understanding.
- The agents surface (`CytokineCommand`) has its own purifier and is not
  yet benchmarked separately; numbers above are the core surface only.
- A cleared verdict grants no permission to call a tool. Detection is
  evidence; your policy layer decides.
- Research-grade, not a certified product. No production certification is
  claimed.

A fast smoke subset of the development corpus runs in PR CI
(`python/tests/test_evals_smoke.py`); the full benchmark is manual, as above.
New bypasses with tests are the most valuable contribution this repo can
receive — see the good first issues.
