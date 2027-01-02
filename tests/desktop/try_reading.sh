#!/bin/sh
# Takes pictures of the help in the window on a Mac, to look at its letters, headings and boxes. For a machine that nobody uses.
#
#     tests/desktop/try_reading.sh ~/Applications/iv.app/Contents/MacOS/iv-window FOLDER_FOR_PICTURES
set -eu
program=$1
pictures=$2
folder=$(mktemp -d)
export XDG_CONFIG_HOME="$folder/config" XDG_STATE_HOME="$folder/state"
mkdir -p "$XDG_CONFIG_HOME/iv" "$pictures"
trap 'rm -rf "$folder"' EXIT

write() { osascript -e "tell application \"System Events\" to keystroke \"$1\"" -e "delay 0.5"; }
escape() { osascript -e 'tell application "System Events" to key code 53' -e "delay 0.3"; }
press_return() { osascript -e 'tell application "System Events" to key code 36' -e "delay 0.7"; }

for theme in blood blood-light; do
    echo "iv.opt.theme = '$theme'" >"$XDG_CONFIG_HOME/iv/init.lua"
    "$program" "$XDG_CONFIG_HOME/iv/init.lua" &
    editor=$!
    sleep 4
    # Between the dot and `opt.theme`.
    write "3lK"
    screencapture -x "$pictures/card-$theme.png"
    write ":help saving"
    press_return
    press_return
    write "3jve"
    screencapture -x "$pictures/page-$theme.png"
    escape
    write ":help sav"
    press_return
    screencapture -x "$pictures/search-$theme.png"
    kill "$editor"
done
