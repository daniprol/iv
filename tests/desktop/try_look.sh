#!/bin/sh
# Changes a Mac between dark and light, and looks whether iv follows while it runs. For a machine that nobody uses.
#
#     tests/desktop/try_look.sh ~/Applications/iv.app/Contents/MacOS/iv-window [FOLDER FOR PICTURES]
set -eu
program=$1
pictures=${2:-}
folder=$(mktemp -d)
export XDG_CONFIG_HOME="$folder/config" XDG_STATE_HOME="$folder/state"
printf 'def greet(name):\n    return f"hello {name}"  # a comment\n' >"$folder/greet.py"

make_dark() { osascript -e "tell application \"System Events\" to tell appearance preferences to set dark mode to $1" >/dev/null; }

# Waits up to 20 seconds until iv has noticed, and takes a picture.
wait_for() {
    for _ in $(seq 80); do
        if [ "$(cat "$XDG_STATE_HOME/iv/look" 2>/dev/null)" = "$1" ]; then
            sleep 1
            if [ -n "$pictures" ]; then screencapture -x "$pictures/$1.png"; fi
            return 0
        fi
        sleep 0.25
    done
    echo "iv didn't notice that the system is $1." >&2
    exit 1
}

make_dark false
"$program" "$folder/greet.py" &
editor=$!
trap 'kill $editor 2>/dev/null || true; rm -rf "$folder"' EXIT
wait_for light
make_dark true
wait_for dark
make_dark false
wait_for light
echo "The window is dark and light like the system."
