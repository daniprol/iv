#!/bin/sh
# Measures how fast iv is. Run it before and after a change that touches the start, keys, or rows.
set -eu
cd "$(dirname "$0")/.."
blood build app.main --release -o target/iv >/dev/null
blood run text_bench.main --release
python3 bench/program.py target/iv
