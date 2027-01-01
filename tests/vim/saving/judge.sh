#!/bin/bash
# Asks real Neovim what every case leaves in the file, and writes it to `expected.jsonl`. Commit that file: the test reads
# only it.
set -euo pipefail
cd "$(dirname "$0")"
"$(../../../tools/install_neovim.sh)" --headless -u NONE -l judge.lua
