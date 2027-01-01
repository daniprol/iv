#!/bin/sh
# Installs iv on a fresh Linux with a desktop, edits a file in the window, and uninstalls it.
#
#     docker run --rm -v "$PWD:/iv" fedora:latest /iv/tests/desktop/try_window.sh
#
# The downloads have to be in target/release. The screen is a virtual one (Xvfb), and the processor does the work of a graphics
# card. So this shows that iv-window starts, draws, and understands keys, and not how it looks.
set -eu
cd "$(dirname "$0")/../.."

# The libraries are the ones that every desktop has. The rest is for the virtual screen, and for typing.
if command -v dnf >/dev/null; then
    dnf install -y -q xorg-x11-server-Xvfb xdotool desktop-file-utils mesa-vulkan-drivers vulkan-loader \
        libwayland-client libxkbcommon libxcb harfbuzz fontconfig freetype dejavu-sans-fonts dejavu-sans-mono-fonts
else
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -q
    apt-get install -y -q curl xvfb xdotool desktop-file-utils mesa-vulkan-drivers libvulkan1 \
        libwayland-client0 libxkbcommon0 libxcb1 libxcb-randr0 libharfbuzz0b libfontconfig1 libfreetype6 fonts-dejavu-core
fi >/dev/null

export DISPLAY=:7 HOME=/root SHELL=/bin/bash
Xvfb :7 -screen 0 1000x700x24 >/dev/null 2>&1 &
IV_DOWNLOADS="file://$PWD/target/release" sh -s -- --yes <install.sh
desktop-file-validate ~/.local/share/applications/iv.desktop
test -f ~/.local/share/icons/hicolor/scalable/apps/iv.svg

# Waits up to 20 seconds until a command works.
wait_until() {
    for _ in $(seq 80); do
        if "$@" >/dev/null 2>&1; then return 0; fi
        sleep 0.25
    done
    echo "This didn't happen: $*" >&2
    exit 1
}
is_closed() { ! kill -0 "$editor"; }

export PATH="$HOME/.local/bin:$PATH"
echo world >notes.txt
iv --window notes.txt &
editor=$!
wait_until xdotool search --onlyvisible --name notes.txt
# The window is there before iv listens to keys.
sleep 1
xdotool type 'ihello '
xdotool key Escape
xdotool type ':wq'
xdotool key Return
wait_until is_closed
test "$(cat notes.txt)" = "hello world"
rm notes.txt

iv uninstall --yes
test ! -e ~/.local/bin/iv-window
test ! -e ~/.local/share/applications/iv.desktop
echo "iv in a window works here."
