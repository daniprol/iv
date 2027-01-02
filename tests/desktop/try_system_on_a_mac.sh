#!/bin/sh
# Uses the menu, drops files, clicks on a notification and opens files from outside, as somebody at a Mac does.
#
#     tests/desktop/try_system_on_a_mac.sh ~/Applications/iv.app [FOLDER FOR PICTURES]
#
# Takes the mouse and the keyboard for a minute. It needs the same rights as try_keys_on_a_mac.sh, and the notification center.
set -eu
app=$1
pictures=${2:-}
tests=$(cd "$(dirname "$0")" && pwd)
folder=$(cd "$(mktemp -d)" && pwd -P)
export XDG_CONFIG_HOME="$folder/config" XDG_STATE_HOME="$folder/state"
cd "$folder"
mkdir -p project "$XDG_CONFIG_HOME/iv"
echo world >notes.txt
echo one >'one file.txt'
echo two >two.txt
echo inside >project/inside.txt
cat >"$XDG_CONFIG_HOME/iv/init.lua" <<'LUA'
iv.keymap.set("n", "<D-d>", ":vsplit<CR>")
iv.command("Later", function()
  iv.run({ "sleep", "2" })
  iv.notify("The build is done.", { title = "make", on_click = function() iv.cmd("write clicked.txt") end })
end)
LUA
clang -fobjc-arc -framework AppKit "$tests/drag_source.m" -o drag_source

events() { osascript -e "tell application \"System Events\" to $1"; }
in_iv() { events "tell (first process whose unix id is $editor) to $1"; }
type_text() { events "keystroke \"$1\"" >/dev/null; sleep 0.5; }
press() { events "keystroke \"$1\" using {command down}" >/dev/null; sleep 0.5; }
escape() { events "key code 53" >/dev/null; sleep 0.3; }
# A folder opens with its tree, where the cursor is. Enter goes to what was found, and Enter opens it.
open_in_the_tree() {
    type_text "/$1"
    for _ in 1 2; do events 'key code 36' >/dev/null; sleep 0.3; done
}
choose() { in_iv "click menu item \"$2\" of menu \"$1\" of menu bar item \"$1\" of menu bar 1" >/dev/null; sleep 0.5; }
picture() { if [ -n "$pictures" ]; then screencapture -x "$pictures/$1.png"; fi; }

wait_until() {
    for _ in $(seq 40); do
        if "$@" >/dev/null 2>&1; then return 0; fi
        sleep 0.25
    done
    echo "This didn't happen: $*" >&2
    echo "In front is $(events 'get name of first process whose frontmost is true')." >&2
    if [ -n "${PICTURE_OF_FAILURE:-}" ]; then screencapture -x "$PICTURE_OF_FAILURE"; fi
    in_iv "get title of every window" >&2 || true
    exit 1
}
has_text() { [ "$(cat "$1")" = "$2" ]; }
# The title may have the folder in front.
has_title() { case "$(in_iv 'get title of first window')" in *"$1") true ;; *) false ;; esac; }
start() {
    wait_until in_iv 'get first window'
    in_iv 'set frontmost to true' >/dev/null
    sleep 1
}

"$app/Contents/MacOS/iv-window" notes.txt &
editor=$!
trap 'kill $editor 2>/dev/null || true; rm -rf "$folder"' EXIT
start

echo "== the menu"
in_iv 'get name of every menu bar item of menu bar 1'
for menu in iv File Edit View Window Help; do
    echo "$menu: $(in_iv "get name of every menu item of menu \"$menu\" of menu bar item \"$menu\" of menu bar 1")"
done
type_text 'ihello '
choose File Save
wait_until has_text notes.txt 'hello world'
choose Edit Undo
choose File Save
wait_until has_text notes.txt 'world'
if [ -n "$pictures" ]; then
    for menu in iv File Edit View Window; do
        in_iv "click menu bar item \"$menu\" of menu bar 1" >/dev/null 2>&1 &
        sleep 1.5
        picture "menu-$menu"
        escape
        escape
        wait $!  || true
    done
fi
in_iv 'set frontmost to true' >/dev/null

echo "== the keys still go through the keymaps"
escape
press d
type_text 'ix'
press s
wait_until has_text notes.txt 'xworld'
type_text 'y'
picture unsaved
press s

echo "== dropped files"
in_iv 'set position of first window to {200, 100}' >/dev/null
sleep 0.5
bounds=$(in_iv 'get {position, size} of first window')
echo "The window is at $bounds."
# The right one of the two splits. The first file is the one in front.
./drag_source 900 400 "$folder/one file.txt" "$folder/two.txt"
wait_until has_title 'one file.txt'
# The left one.
./drag_source 400 400 "$folder/two.txt"
wait_until has_title 'two.txt'
picture dropped
./drag_source 400 400 "$folder/project"
sleep 1
picture dropped-folder
open_in_the_tree inside
wait_until has_title 'inside.txt'

echo "== a notification"
type_text ':Later'
events 'key code 36' >/dev/null
open -a Finder
# The first time, the system asks whether iv may do this.
click_on_it() {
    osascript "$tests/click_notification.applescript" '“iv” Notifications' Allow 2>/dev/null || true
    picture notification
    osascript "$tests/click_notification.applescript" make press
}
wait_until click_on_it
wait_until test -f project/clicked.txt
is_in_front() { [ "$(in_iv 'get frontmost')" = true ]; }
wait_until is_in_front
kill $editor
wait $editor 2>/dev/null || true

echo "== a file that the Finder opens, first without iv and then with it"
/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister -f "$app"
open -a "$app" --env XDG_CONFIG_HOME="$XDG_CONFIG_HOME" --env XDG_STATE_HOME="$XDG_STATE_HOME" "$folder/one file.txt"
find_editor() { editor=$(pgrep -n -f "$app/Contents/MacOS/iv-window"); }
wait_until find_editor
start
wait_until has_title "one file.txt"
open -a "$app" "$folder/two.txt"
wait_until has_title "two.txt"
picture opened
# The Dock sends a dropped folder in the same way.
open -a "$app" "$folder/project"
sleep 1
open_in_the_tree inside
wait_until has_title "inside.txt"
choose iv 'Quit iv'
is_closed() { ! kill -0 "$editor"; }
wait_until is_closed
echo "The menu, dropped files and files from outside work."
