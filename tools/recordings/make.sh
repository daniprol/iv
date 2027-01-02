#!/bin/sh
# Makes the animations of the README again, in art/readme: tools/recordings/make.sh [code] [git]
# Needs target/iv, Python, npm, ffmpeg, and Node with Playwright and its Chromium.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
iv=$here/../..
work=$iv/target/recordings
mkdir -p "$work"
cd "$work"
if [ ! -d node_modules ]; then
    npm install --silent --prefix . typescript@7 @types/node @xterm/xterm
fi
if [ ! -d fonts ]; then
    curl -fsSL -o font.zip https://github.com/JetBrains/JetBrainsMono/releases/download/v2.304/JetBrainsMono-2.304.zip
    unzip -q font.zip 'fonts/ttf/*'
fi
[ $# -gt 0 ] || set -- code git
for name in "$@"; do
    python3 "$here/$name.py"
    node "$here/draw.js" "$name"
    ffmpeg -v error -y -f concat -i "frames-$name/list.txt" -fps_mode vfr \
        -vf 'split[a][b];[a]palettegen=max_colors=96[p];[b][p]paletteuse=dither=none:diff_mode=rectangle' "$iv/art/readme/$name.gif"
done
