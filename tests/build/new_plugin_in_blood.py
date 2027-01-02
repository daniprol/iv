#!/usr/bin/env python3
"""Does what somebody does who has never seen Blood: makes a plugin, adds it to the settings, builds iv, and uses the plugin. iv in a
window gets it too. For that, Linux needs what tools/prepare_linux_window.sh says, and a screen.

    tests/build/new_plugin_in_blood.py target/iv

It takes some minutes, so it isn't a part of tools/check.sh. CI runs it when something changes that it needs."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJECT = Path(__file__).parents[2]
sys.path.insert(0, str(PROJECT / "tools"))
from session import Session  # noqa: E402
from terminals import WINDOWS  # noqa: E402


def see_words(iv, folder):
    """Runs the command of the plugin."""
    session = Session(iv, ["notes.txt"], folder)
    session.wait_for("one two three")
    # A slow computer shows the text before it has read the settings, and then it says "3 words".
    end = time.monotonic() + 10
    while "3 mots" not in session.screen.text():
        assert time.monotonic() < end, session.picture()
        session.type(":mywords\r")
        time.sleep(0.1)
        session.read_what_is_there()
    session.type(":plugins\r")
    session.wait_for("loaded")
    session.type(":q!\r:q!\r")
    assert session.exit_code() == 0


def open_window(program, folder, environment):
    """Only until the first picture. What the plugin does is the same code in both programs, so here it has to be in there."""
    assert b"Says how many words" in program.read_bytes()
    subprocess.run([program, "--measure-start", "0", "notes.txt"], cwd=folder, env=environment, check=True, timeout=60)


def install(iv, home):
    """As the installers do it, as far as `iv build` looks at it. Answers where iv is, and where the program for the window will be."""
    place = home / "bin" / iv.name
    place.parent.mkdir()
    shutil.copy(iv, place)
    window = place.with_name(iv.name.replace("iv", "iv-window"))
    window.write_text("the old one")
    if WINDOWS:
        (home / "bin/uninstall.ps1").write_text("")
    else:
        (home / ".local/share/iv").mkdir(parents=True)
        (home / ".local/share/iv/installed-files").write_text(f"{place}\n{window}\n")
    return place, home / "Applications/iv.app/Contents/MacOS/iv-window" if sys.platform == "darwin" else window


def main():
    # Blood's own folder stays the real one, or it would have to come from the network again.
    blood = Path(os.environ["LOCALAPPDATA"], "Programs/Blood/bin") if WINDOWS else Path.home() / ".blood/bin"
    with tempfile.TemporaryDirectory() as name:
        home = Path(name).resolve()
        iv, window = install(Path(sys.argv[1]).resolve(), home)
        environment = {
            "PATH": f"{blood}{os.pathsep}{os.environ['PATH']}", "HOME": str(home), "XDG_CONFIG_HOME": str(home),
            "BLOOD_HOME": str(blood.parent), "IV_SOURCE": str(PROJECT),
        }
        if "DISPLAY" in os.environ:
            environment["DISPLAY"] = os.environ["DISPLAY"]
        if WINDOWS:
            # Compilers need many of the others there.
            environment = {**os.environ, **environment, "USERPROFILE": str(home)}
        (home / "notes.txt").write_text("one two three\n")
        subprocess.run([iv, "new-plugin", "my-words", "--blood"], cwd=home, env=environment, check=True)
        (home / "iv").mkdir()
        (home / "iv/init.lua").write_text('iv.pack.add("~/my-words", { options = { noun = "mots" } })\n')

        session = Session(str(iv), ["notes.txt"], home)
        session.wait_for("my-words is written in Blood.")
        session.type(":q!\r")
        assert session.exit_code() == 0

        subprocess.run([iv, "build", "--yes"], cwd=home, env=environment, check=True)
        see_words(str(iv), home)
        open_window(window, home, environment)
    print("The plugin works.")


if __name__ == "__main__":
    main()
