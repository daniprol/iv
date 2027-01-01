#!/bin/sh
# Starts the app as the Finder does, and looks whether it finds a program that only the shell knows, and works in the home folder. For a machine that nobody
# uses, because it changes the settings of the shell and of iv.
#
#     tests/desktop/try_finder.sh ~/Applications/iv.app
set -eu
folder=$(mktemp -d)
printf '#!/bin/sh\npwd > "%s/answer"\n' "$folder" >"$folder/only-the-shell-knows"
chmod +x "$folder/only-the-shell-knows"
for settings in ~/.zprofile ~/.bash_profile; do printf '\nexport PATH="%s:$PATH"\n' "$folder" >>"$settings"; done
mkdir -p ~/.config/iv
echo 'iv.run({ "only-the-shell-knows" })' >~/.config/iv/init.lua

open "$1"
for _ in $(seq 60); do
    if [ -s "$folder/answer" ]; then
        rm ~/.config/iv/init.lua
        pkill iv-window
        if [ "$(cat "$folder/answer")" != "$(cd ~ && pwd -P)" ]; then
            echo "The app works in $(cat "$folder/answer"), and not in the home folder." >&2
            exit 1
        fi
        echo "The app has found the program, and works in the home folder."
        exit 0
    fi
    sleep 0.25
done
echo "The app didn't find the program." >&2
exit 1
