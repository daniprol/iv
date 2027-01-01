#!/bin/bash
# Asks real Neovim where the patterns of every case match, and writes it to `expected`. Takes names of case files without
# `.txt`, or nothing for all of them. Commit what it writes: the tests read only that.
set -euo pipefail
cd "$(dirname "$0")"
nvim=$(../../../tools/install_neovim.sh)
mkdir -p expected
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
    for file in cases/*.txt; do names+=("$(basename "$file" .txt)"); done
fi
for name in "${names[@]}"; do "$nvim" --headless -u NONE -l judge.lua "cases/$name.txt" "expected/$name.jsonl"; done
