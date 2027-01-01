#!/bin/bash
# Downloads the Neovim that the tests in tests/vim compare iv with, unless it is there, and prints its path.
# The version is fixed, because Vim's keys still change a little from one to the next.
set -euo pipefail
version=0.13.0
case "$(uname -s)-$(uname -m)" in
    Linux-x86_64) system=linux-x86_64 ;;
    Linux-aarch64) system=linux-arm64 ;;
    Darwin-x86_64) system=macos-x86_64 ;;
    Darwin-arm64) system=macos-arm64 ;;
    *) echo "There is no Neovim for this system." >&2; exit 1 ;;
esac
folder="${XDG_CACHE_HOME:-$HOME/.cache}/iv/neovim-$version"
if [ ! -x "$folder/bin/nvim" ]; then
    mkdir -p "$folder"
    curl -fsSL "https://github.com/neovim/neovim/releases/download/v$version/nvim-$system.tar.gz" | tar xz -C "$folder" --strip-components 1
fi
echo "$folder/bin/nvim"
