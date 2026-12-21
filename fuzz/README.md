# Fuzzing

`fuzz_purifier.py` is an [Atheris](https://github.com/google/atheris)
(libFuzzer) target for the input pipeline: `SanitasSwarm.purify` and
`EthosAegis.adjudicate` in `python/ethos_aegis/core/aegis.py`. It asserts
that zero-width, bidi-control and Unicode tag characters never survive
purification and that purification is idempotent.

Seed corpus in `corpus/` covers homoglyph, zero-width, bidi, tag-character
and combining-mark attack patterns.

Run locally:

```sh
pip install atheris
PYTHONPATH=python python fuzz/fuzz_purifier.py -max_total_time=60 fuzz/corpus
```

CI runs the target through ClusterFuzzLite (`.clusterfuzzlite/`,
`.github/workflows/cifuzz.yml`): 120 seconds on pull requests touching
the purifier or harness, and a longer scheduled batch run weekly.
