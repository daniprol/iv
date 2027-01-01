#!/bin/bash
# Asks real Neovim what the keys of every case do, and writes it to `expected`. Takes names of case files
# without `.txt`, or nothing for all of them. Commit what it writes: the tests read only that.
set -euo pipefail
cd "$(dirname "$0")"
nvim=$(../../tools/install_neovim.sh)
mkdir -p expected
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
    for file in cases/*.txt; do names+=("$(basename "$file" .txt)"); done
fi
# Each case starts a Neovim, which mostly waits. So many files at once cost little.
printf '%s\n' "${names[@]}" | xargs -P 8 -I NAME "$nvim" --headless -u NONE -l judge.lua cases/NAME.txt expected/NAME.jsonl
