#!/bin/sh
# Installs iv, or updates it. It asks before it changes anything.
#
#     curl -fsSL https://github.com/daniprol/iv/releases/latest/download/install.sh | sh
#
# `iv update` runs the newest version of this script too, so updating and installing are the same.
set -eu

help="Installs iv, or updates it.

    --yes           doesn't ask, for scripts
    --folder PATH   where the program goes, instead of ~/.local/bin
    --window        on Linux: iv in a window too, also where the installer finds no desktop
    --no-window     on Linux: only iv for the terminal
    --help          this text

With curl, put them after \`sh -s --\`:

    curl -fsSL https://github.com/daniprol/iv/releases/latest/download/install.sh | sh -s -- --yes"

# Tests install from a folder on this computer.
downloads=${IV_DOWNLOADS:-https://github.com/daniprol/iv/releases/latest/download}
# The full path of each installed file, one per line. `iv uninstall` deletes these, and `iv update` needs to know whether
# iv came from here or, for example, from a package manager.
data_folder=${XDG_DATA_HOME:-$HOME/.local/share}
installed_files=$data_folder/iv/installed-files
# iv in a window on a Mac, for the Dock and Spotlight. There, `iv-window` is a small script that starts it.
mac_app=$HOME/Applications/iv.app

yes=false
# Whether iv in a window comes too. Without an answer, `choose_window` decides.
window=
folder=
unpacked=

# Everything is in functions, and the last line calls `main`. So if the download of this script breaks off, nothing runs.
main() {
    read_arguments "$@"
    system=$(name_of_system)
    find_newest_version
    choose_folder
    choose_window
    if [ -z "$current" ]; then show_logo; fi
    ask_to_install
    download
    put_in_place
    echo "iv $version is installed."
    if [ -z "$current" ]; then make_it_easy_to_start; fi
    if $window; then
        echo "In a window: iv --window notes.txt, or iv among the apps of your desktop."
    elif [ -n "$current" ] && has_desktop; then
        echo "iv can open in a window too. To get that, run the installer with --window: https://github.com/daniprol/iv#install"
    fi
}

read_arguments() {
    while [ $# -gt 0 ]; do
        case $1 in
            --yes) yes=true ;;
            --window) window=true ;;
            --no-window) window=false ;;
            --folder)
                [ $# -gt 1 ] || stop "--folder needs a path."
                folder=$2
                shift ;;
            --help) echo "$help"; exit ;;
            *) stop "The installer doesn't know $1.

$help" ;;
        esac
        shift
    done
}

# The names that the downloads use.
name_of_system() {
    case "$(uname -s) $(uname -m)" in
        "Linux x86_64") echo linux-x86_64 ;;
        "Linux aarch64" | "Linux arm64") echo linux-arm64 ;;
        "Darwin arm64") echo macos-arm64 ;;
        "Darwin x86_64")
            # A terminal that runs under Rosetta says x86_64 on Apple silicon too.
            [ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = 1 ] || stop "iv needs a Mac with Apple silicon."
            echo macos-arm64 ;;
        *) stop "There is no iv for $(uname -s) on $(uname -m) yet, only for Linux and macOS." ;;
    esac
}

# The list of checksums also says which version is the newest. A line is: CHECKSUM  iv-0.1.0-linux-x86_64.tar.gz
find_newest_version() {
    checksums=$(curl -fsSL "$downloads/checksums.txt") || stop "Can't find the newest version of iv at $downloads."
    line=$(echo "$checksums" | grep -e "-$system\.tar\.gz\$") || stop "The newest version of iv has no download for $system."
    checksum=${line%% *}
    archive=${line##* }
    version=${archive#iv-}
    version=${version%"-$system.tar.gz"}
}

# Sets `folder`, and `current`: the version that is there now, or nothing.
choose_folder() {
    current=
    if [ -z "$folder" ] && [ -f "$installed_files" ]; then
        folder=$(dirname "$(head -n 1 "$installed_files")")
    fi
    folder=${folder:-$HOME/.local/bin}
    # As a full path without links, since `iv update` compares it with its own.
    if [ -d "$folder" ]; then folder=$(cd "$folder" && pwd -P); fi
    [ -e "$folder/iv" ] || return 0
    stop_if_not_ours "$folder/iv"
    # One that doesn't start is replaced like any other.
    current=$("$folder/iv" --version 2>/dev/null </dev/null) || current="iv that doesn't start"
}

# Sets `window`. A server only gets iv for the terminal. An update brings what was there before.
choose_window() {
    case $system in linux-*) ;; *) window=true ;; esac
    if [ -n "$window" ]; then return; fi
    window=false
    if [ -n "$current" ]; then
        if has_window; then window=true; fi
    elif has_desktop; then
        window=true
    fi
}

has_window() { grep -qxF "$folder/iv-window" "$installed_files" 2>/dev/null; }

has_desktop() {
    if [ -n "${WAYLAND_DISPLAY:-}${DISPLAY:-}" ]; then return 0; fi
    # Without these, somebody may still be logged in from another computer. Each desktop has a file here, for the login screen.
    old_ifs=$IFS
    IFS=:
    for shared in ${XDG_DATA_DIRS:-/usr/local/share:/usr/share}; do
        for session in "$shared"/wayland-sessions/*.desktop "$shared"/xsessions/*.desktop; do
            if [ -e "$session" ]; then IFS=$old_ifs; return 0; fi
        done
    done
    IFS=$old_ifs
    return 1
}

# The same as art/logo.txt, since this script has to be a single file. A test compares them.
show_logo() {
    case ${LC_ALL:-${LC_CTYPE:-${LANG:-}}} in
        *UTF-8* | *utf-8* | *UTF8* | *utf8*) ;;
        *) return 0 ;;
    esac
    red=''
    normal=''
    if [ -t 1 ] && [ -z "${NO_COLOR:-}" ]; then
        red=$(printf '\033[31m')
        normal=$(printf '\033[0m')
    fi
    # With braces, since the shell of macOS takes a block after the name for a part of it.
    cat <<LOGO

${red}  ▄█▄
 █████
  ▀▀▀${normal}
█████   ███     ███
  ███   ▀██▄   ▄██▀
  ███    ▀██▄ ▄██▀
  ███     ▀██▄██▀
███████    █████  ${red}███████${normal}

LOGO
}

stop_if_not_ours() {
    if [ -e "$1" ] && ! grep -qxF "$1" "$installed_files" 2>/dev/null; then
        stop "$1 is there already, but not from this installer. Move it away, or choose another place with --folder."
    fi
}

ask_to_install() {
    with_window=
    case $system in linux-*) if $window; then with_window=", also in a window for your desktop"; fi ;; esac
    if [ "$current" = "iv $version" ] && { [ -z "$with_window" ] || has_window; }; then
        echo "You have iv $version, and there is nothing newer."
        exit
    elif [ -n "$current" ]; then
        question="You have $current, in $folder. Replace it with iv $version$with_window?"
    else
        question="Install iv $version in $folder$with_window?"
    fi
    ask "$question" || stop "Nothing was changed."
}

# Enter means yes. This script comes through the standard input, so the answer has to come from the terminal itself.
ask() {
    if $yes; then return 0; fi
    (: </dev/tty) 2>/dev/null || stop "Nobody can answer here. Use --yes to install without a question."
    printf '%s [Y/n] ' "$1" >/dev/tty
    read -r answer </dev/tty || answer=no
    case $answer in
        "" | y | Y | yes | Yes) ;;
        *) return 1 ;;
    esac
}

# Unpacks next to the old program, so that replacing it is one step and can't stop halfway.
download() {
    mkdir -p "$folder" || stop "Can't make the folder $folder. Choose another one with --folder."
    folder=$(cd "$folder" && pwd -P)
    unpacked=$(mktemp -d "$folder/.iv-install.XXXXXX") || stop "Can't write in $folder. Choose another one with --folder."
    trap 'rm -rf "$unpacked"' EXIT
    trap 'exit 1' HUP INT TERM
    curl -fL --progress-bar "$downloads/$archive" -o "$unpacked/$archive" || stop "Can't download $downloads/$archive."
    [ "$(checksum_of "$unpacked/$archive")" = "$checksum" ] || stop "The download is damaged. Please try again."
    tar -xzf "$unpacked/$archive" -C "$unpacked"
    "$unpacked/bin/iv" --version >/dev/null </dev/null || stop "iv $version doesn't run on this computer, so nothing was changed."
    case $system in linux-*) prepare_window ;; esac
}

# What belongs to the window on Linux: `iv-window`, and in `share` its entry for the menu and its icon.
prepare_window() {
    # Unlike `iv`, it uses libraries of the system. This only loads them, and opens nothing.
    if $window && ! "$unpacked/bin/iv-window" --version >/dev/null 2>&1 </dev/null; then
        window=false
        echo "You only get iv for the terminal, because iv in a window doesn't start on this computer:" >&2
        ldd "$unpacked/bin/iv-window" 2>&1 | grep 'not found' >&2 || true
    fi
    if $window; then
        # With full paths, since the desktop may not look in our folders, or only after the next login.
        menu_entry=$unpacked/share/applications/iv.desktop
        sed -e "s|^Exec=.*|Exec=\"$folder/iv-window\" %f|" \
            -e "s|^Icon=.*|Icon=$data_folder/icons/hicolor/scalable/apps/iv.svg|" "$menu_entry" >"$unpacked/iv.desktop"
        mv "$unpacked/iv.desktop" "$menu_entry"
    else
        rm -rf "$unpacked/bin/iv-window" "$unpacked/share"
    fi
}

checksum_of() {
    # macOS has `shasum`, and most of Linux has `sha256sum`.
    if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d ' ' -f 1
}

put_in_place() {
    new_files=$(list_new_files)
    echo "$new_files" | while read -r file; do stop_if_not_ours "$file"; done
    mkdir -p "$(dirname "$installed_files")"
    # First the list. If we stop in between, `iv uninstall` still finds everything.
    echo "$new_files" >"$installed_files"
    for file in "$unpacked"/bin/*; do mv -f "$file" "$folder/"; done
    if [ -d "$unpacked/iv.app" ]; then
        mkdir -p "$HOME/Applications"
        # An app is a folder, and `mv` would put the new one inside the old one.
        rm -rf "$mac_app"
        mv "$unpacked/iv.app" "$mac_app"
    fi
    if [ -d "$unpacked/share" ]; then
        cp -R "$unpacked/share/." "$data_folder/"
        # So that file managers offer iv under "Open with". Not every desktop has or needs this.
        update-desktop-database "$data_folder/applications" 2>/dev/null || true
    fi
}

# Where everything goes that we have unpacked. The programs come first, since `choose_folder` looks at the first line.
list_new_files() {
    for file in "$unpacked"/bin/*; do echo "$folder/${file##*/}"; done
    if [ -d "$unpacked/iv.app" ]; then echo "$mac_app"; fi
    if [ -d "$unpacked/share" ]; then (cd "$unpacked/share" && find . -type f) | sed "s|^\.|$data_folder|"; fi
}

# After the first installation: says how to start iv, and offers to put its folder in the PATH.
make_it_easy_to_start() {
    case ":$PATH:" in
        *":$folder:"*)
            found=$(command -v iv)
            if [ "$found" != "$folder/iv" ]; then echo "But \`iv\` starts $found, which comes first in your PATH."; fi
            echo "To start: iv notes.txt"
            return ;;
    esac
    choose_shell_settings
    if [ -n "$shell_settings" ] && grep -qxF "$path_line" "$shell_settings" 2>/dev/null; then
        echo "Open a new terminal, and start it: iv notes.txt"
    elif [ -n "$shell_settings" ] && ask "Your shell doesn't look in $folder yet. Add a line for that to $shell_settings?"; then
        mkdir -p "$(dirname "$shell_settings")"
        printf '\n# For iv\n%s\n' "$path_line" >>"$shell_settings"
        echo "Open a new terminal, and start it: iv notes.txt"
    else
        echo "To start it: $folder/iv notes.txt"
        echo "For \`iv\` alone, add $folder to your PATH."
    fi
}

# Sets the file with the settings of the user's shell, and the line to add there. No file means that we don't know the shell.
choose_shell_settings() {
    path_line="export PATH=\"$folder:\$PATH\""
    case ${SHELL:-} in
        */zsh) shell_settings=${ZDOTDIR:-$HOME}/.zshrc ;;
        */bash)
            shell_settings=$HOME/.bashrc
            # Terminals on macOS start a login shell, which reads the first of these two that is there.
            if [ "$(uname -s)" = Darwin ]; then
                shell_settings=$HOME/.bash_profile
                [ -f "$shell_settings" ] || shell_settings=$HOME/.profile
            fi ;;
        */fish)
            shell_settings=${XDG_CONFIG_HOME:-$HOME/.config}/fish/config.fish
            path_line="fish_add_path \"$folder\"" ;;
        *) shell_settings= ;;
    esac
}

stop() {
    echo "$1" >&2
    exit 1
}

main "$@"
