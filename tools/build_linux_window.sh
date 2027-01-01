#!/bin/sh
# Builds `iv-window` for Linux, so that it runs on many systems: tools/build_linux_window.sh target/iv-window
#
# It needs Docker, and Blood in ~/.blood. Most libraries that it uses are on every desktop. A program only runs where they are at
# least as new as where it was built, so we build on an old system: AlmaLinux 9, which has glibc 2.34 from 2021.
#
# The one library that nobody has is wgpu-native, which draws with the graphics card. It goes inside the program.
set -eu
cd "$(dirname "$0")/.."

if [ "${1:-}" != --inside ]; then
    docker run --rm -v "$PWD:/iv" -v "$HOME/.blood:/root/.blood" -v "$HOME/.cache/blood:/root/.cache/blood" \
        almalinux:9 /iv/tools/build_linux_window.sh --inside "$1" "$(id -u):$(id -g)"
    exit
fi

# From here on, we are inside the container.
output=$2
owner=$3
dnf install -y -q clang lld unzip wayland-devel libxkbcommon-devel libxcb-devel freetype-devel harfbuzz-devel fontconfig-devel

case $(uname -m) in
    x86_64) checksum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a ;;
    aarch64) checksum=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a ;;
esac
wgpu=$(mktemp -d)
curl -fsSL "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-$(uname -m)-release.zip" -o "$wgpu/wgpu.zip"
echo "$checksum  $wgpu/wgpu.zip" | sha256sum --check
unzip -q "$wgpu/wgpu.zip" -d "$wgpu"
# Blood looks in /usr/local. Without the `.so` file there, the linker takes the `.a`, which puts the library into the program.
mkdir -p /usr/local/include/webgpu
cp "$wgpu"/include/webgpu/*.h /usr/local/include/webgpu/
cp "$wgpu/lib/libwgpu_native.a" /usr/local/lib/

BLOOD_CPU=generic /root/.blood/bin/blood build app_window.main --release -o "$output"
# Everything that we have written here belongs to the user outside, and not to root.
chown -R "$owner" target /root/.cache/blood
