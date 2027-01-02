#!/bin/sh
# Builds `iv-window` for Linux, so that it runs on many systems: tools/build_linux_window.sh target/iv-window
#
# With a second name, such as target/window_bench, it also builds the program that bench/window.py measures next to it.
#
# It needs Docker, and Blood in ~/.blood. Most libraries that it uses are on every desktop. A program only runs where they are at
# least as new as where it was built, so we build on an old system: AlmaLinux 9, which has glibc 2.34 from 2021.
#
# The one library that nobody has draws with the graphics card. It goes inside the program: see prepare_linux_window.sh.
set -eu
cd "$(dirname "$0")/.."

if [ "${1:-}" != --inside ]; then
    docker run --rm -v "$PWD:/iv" -v "$HOME/.blood:/root/.blood:ro" almalinux:9 /iv/tools/build_linux_window.sh --inside "$1" "$(id -u):$(id -g)" "${2:-}"
    exit
fi

# From here on, we are inside the container.
output=$2
owner=$3
empty_window=$4
dnf install -y -q clang lld git unzip wayland-devel libxkbcommon-devel libxcb-devel freetype-devel harfbuzz-devel fontconfig-devel

# Not in the project, because this one is for the container and not for the system outside.
tools/prepare_linux_window.sh /root/window_tools
export BLOOD_CC=/root/window_tools/bin/wgpu-clang
BLOOD_CPU=generic /root/.blood/bin/blood build app_window.main --release -o "$output"
if [ -n "$empty_window" ]; then BLOOD_CPU=generic /root/.blood/bin/blood build window_bench.main --release -o "$empty_window"; fi
# What we have written belongs to the user outside, and not to root.
chown -R "$owner" target
