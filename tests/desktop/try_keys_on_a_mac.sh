#!/bin/sh
# Presses the keys that every Mac program has in the window of iv, and looks at the files that it saves.
#
#     tests/desktop/try_keys_on_a_mac.sh ~/Applications/iv.app/Contents/MacOS/iv-window
#
# Takes the keyboard for half a minute, so don't type meanwhile. The program that runs this needs the right to control the
# computer: System Settings, Privacy & Security, Accessibility.
set -eu
program=$1
folder=$(mktemp -d)
export XDG_CONFIG_HOME="$folder/config"
cd "$folder"
echo world >notes.txt

events() { osascript -e "tell application \"System Events\" to $1" >/dev/null; }
press() { events "keystroke \"$1\" using {command down}"; sleep 0.3; }
press_with_shift() { events "keystroke \"$1\" using {command down, shift down}"; sleep 0.3; }
type_text() { events "keystroke \"$1\""; sleep 0.3; }
escape() { events "key code 53"; sleep 0.3; }

# Waits up to 10 seconds until a command works.
wait_until() {
    for _ in $(seq 40); do
        if "$@" >/dev/null 2>&1; then return 0; fi
        sleep 0.25
    done
    echo "This didn't happen: $*" >&2
    cat notes.txt >&2
    exit 1
}
has_text() { [ "$(cat "$1")" = "$2" ]; }
is_clipboard() { [ "$(pbpaste)" = "$1" ]; }
are_windows() { [ "$(pgrep -f "$program" | wc -l)" -eq "$1" ]; }

"$program" notes.txt &
editor=$!
trap 'kill $editor 2>/dev/null || true; rm -rf "$folder"' EXIT
wait_until events "get first window of (first process whose unix id is $editor)"
events "set frontmost of (first process whose unix id is $editor) to true"
sleep 1

type_text 'ihello '
press s
wait_until has_text notes.txt 'hello world'
press a
press c
wait_until is_clipboard 'hello world'

type_text '0ix'
press z
press_with_shift z
press s
wait_until has_text notes.txt 'xhello world'
press z
press v
press s
wait_until has_text notes.txt 'hello world
hello world'

press n
wait_until are_windows 2
sleep 1
press w
wait_until are_windows 1

events "set frontmost of (first process whose unix id is $editor) to true"
escape
press ,
sleep 0.5
type_text 'iiv.opt.number = true'
press s
wait_until has_text "$XDG_CONFIG_HOME/iv/init.lua" 'iv.opt.number = true'
press +
press -
press 0
press w
wait_until are_windows 0
echo "The keys of the Mac work."
