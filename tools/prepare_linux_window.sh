#!/bin/sh
# Gets what Blood needs to build iv in a window on Linux, and puts it into a folder:
#
#     tools/prepare_linux_window.sh target/window_tools
#     BLOOD_CC=target/window_tools/bin/wgpu-clang blood build app_window.main --release -o target/iv-window
#
# Without these things, Blood builds a program that only says that it can't open a window. So this stops if something is missing, and
# says how to install it. `iv build` uses it too, and shows what it says.
set -eu

mkdir -p "$1"
folder=$(cd "$1" && pwd)
libraries="-lwayland-client -lxkbcommon -lxcb -lxcb-randr -lfreetype -lharfbuzz -lfontconfig"

main() {
    find_clang
    if [ -z "$clang" ] || ! has_libraries || ! command -v curl >/dev/null || ! command -v unzip >/dev/null; then
        echo "On Linux, building iv in a window needs Clang 19 or newer and some packages for developers. $(how_to_install)" >&2
        exit 1
    fi
    if [ ! -f "$folder/lib/libwgpu_native.a" ]; then get_graphics_library; fi
    write_compiler
}

# Blood's `ui` uses `#embed`, which came with Clang 19. Debian and Ubuntu have a name for each version.
find_clang() {
    for clang in clang clang-22 clang-21 clang-20 clang-19; do
        version=$(echo __clang_major__ | "$clang" -E -P - 2>/dev/null) || continue
        if [ "$version" -ge 19 ]; then return; fi
    done
    clang=
}

# Whether a program can use them. Most desktops have the libraries themselves, but not what a compiler needs.
has_libraries() {
    # shellcheck disable=SC2086 # Each library is a word of its own.
    "$clang" -x c -I/usr/include/freetype2 -I/usr/include/harfbuzz - $libraries -o /dev/null 2>/dev/null <<'END'
#include <wayland-client.h>
#include <xkbcommon/xkbcommon.h>
#include <xcb/xcb.h>
#include <xcb/randr.h>
#include <ft2build.h>
#include <hb-ft.h>
#include <fontconfig/fontconfig.h>
int main(void) { return 0; }
END
}

how_to_install() {
    if command -v apt-get >/dev/null; then
        echo "This installs them: sudo apt install clang-19 curl unzip libwayland-dev libxkbcommon-dev libxcb1-dev libxcb-randr0-dev libfreetype-dev libharfbuzz-dev libfontconfig-dev"
    elif command -v dnf >/dev/null; then
        echo "This installs them: sudo dnf install clang lld curl unzip wayland-devel libxkbcommon-devel libxcb-devel freetype-devel harfbuzz-devel fontconfig-devel"
    elif command -v pacman >/dev/null; then
        echo "This installs them: sudo pacman -S --needed clang lld curl unzip wayland libxkbcommon libxcb freetype2 harfbuzz fontconfig"
    else
        echo "These are curl, unzip, and the headers of wayland, libxkbcommon, libxcb, freetype, harfbuzz and fontconfig."
    fi
}

# wgpu-native draws with the graphics card, and no system has it. Without its `.so` file, the linker takes the `.a`, which puts the
# library into the program.
get_graphics_library() {
    case $(uname -m) in
        x86_64) checksum=95a4d90c071005a98d03eab348beaa6b07e16eb00d1dcdb9f8348f75eb97ec5a ;;
        aarch64) checksum=015fcdf1dbae82e614a783cc38017e5399ae0927a889fe9b69c9b664bc61b47a ;;
        *) echo "iv in a window doesn't run on $(uname -m)." >&2; exit 1 ;;
    esac
    download=$folder/download
    rm -rf "$download"
    mkdir -p "$download" "$folder/include/webgpu" "$folder/lib"
    curl -fsSL "https://github.com/gfx-rs/wgpu-native/releases/download/v29.0.1.1/wgpu-linux-$(uname -m)-release.zip" -o "$download/wgpu.zip"
    echo "$checksum  $download/wgpu.zip" | sha256sum --check --quiet
    unzip -q "$download/wgpu.zip" -d "$download"
    cp "$download"/include/webgpu/*.h "$folder/include/webgpu/"
    # `ui` draws only with Vulkan, but wgpu also starts the drivers for OpenGL unless somebody tells it. That takes 9 ms each time a
    # window opens, and more with some drivers. `ui` uses this name to start it, so we give the name a new meaning.
    cat >>"$folder/include/webgpu/wgpu.h" <<'END'
#undef WGPU_INSTANCE_DESCRIPTOR_INIT
#define WGPU_INSTANCE_DESCRIPTOR_INIT { .nextInChain = (WGPUChainedStruct *)&(WGPUInstanceExtras){ \
    .chain.sType = (WGPUSType)WGPUSType_InstanceExtras, .backends = WGPUInstanceBackend_Vulkan } }
END
    # This one comes last, because we look for it to see whether we have everything.
    mv "$download/lib/libwgpu_native.a" "$folder/lib/"
    rm -r "$download"
}

# Blood clears the usual variables for more folders, so it gets a Clang that knows ours. The names of this file and of its folder matter
# to Blood. With `UI_…=1`, something that is missing stops the build.
write_compiler() {
    mkdir -p "$folder/bin"
    cat >"$folder/bin/wgpu-clang" <<END
#!/bin/sh
exec $clang -Wno-unused-command-line-argument -DUI_LINUX_HAS_WGPU=1 -DUI_LINUX_HAS_SHELL=1 -DUI_LINUX_HAS_TEXT=1 \\
    -I"$folder/include" -L"$folder/lib" "\$@"
END
    chmod +x "$folder/bin/wgpu-clang"
}

main
