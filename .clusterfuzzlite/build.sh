#!/bin/bash -eu
cd "$SRC/ethos-aegis"
pip3 install --no-cache-dir --no-deps ./python
compile_python_fuzzer fuzz/fuzz_purifier.py
