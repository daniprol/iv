"""Copying to other programs, and pasting from them. The programs for it are pretended: they keep the text in a file."""

import os
import platform
import shutil
import subprocess
import time

from session import Session
from terminals import WINDOWS

# Like the real ones on Linux, it leaves something behind that keeps its output open. It has to stay alive when iv ends.
PRETENDED = """#!/bin/sh
case "$*" in
    *-o*|*no-newline*) cat "$HOME/clipboard" ;;
    *) case "$0" in
        *pbpaste) cat "$HOME/clipboard" ;;
        *) cat > "$HOME/new" && mv "$HOME/new" "$HOME/clipboard"; (sleep 1; echo alive >> "$HOME/left-behind") & ;;
    esac ;;
esac
"""


def variables_with_clipboard(folder):
    programs = folder / "programs"
    programs.mkdir()
    for name in ["xclip", "pbcopy", "pbpaste"]:
        (programs / name).write_text(PRETENDED)
        (programs / name).chmod(0o755)
    return {"PATH": f"{programs}:{os.environ['PATH']}", "DISPLAY": ":99"}


def wait_for_text(file, text):
    end = time.time() + 10
    while not file.exists() or file.read_text() != text:
        assert time.time() < end, f"{file.name} has {file.read_text() if file.exists() else 'nothing'!r} and not {text!r}"
        time.sleep(0.02)


def powershell(command):
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", f"[Console]::OutputEncoding = [Text.Encoding]::UTF8; {command}"], capture_output=True, check=True,
    )
    return result.stdout.decode().rstrip("\r\n")


def test_uses_the_clipboard_of_windows(iv, folder):
    """The real one. Other tests copy too, and may take it away, so this tries a few times."""
    if not WINDOWS:
        return
    (folder / "a.txt").write_text("één\n", encoding="utf-8")
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("één")

    def copies():
        session.type('"+yiw')
        time.sleep(0.1)
        return powershell("Get-Clipboard") == "één"

    def pastes():
        powershell("Set-Clipboard ('zw' + [char]0xF6 + 'lf')")
        session.type('"+p')
        session.wait_until(lambda screen: session.screen.lines()[0].strip() != "één", "a text from the clipboard")
        found = "zwölf" in session.screen.lines()[0]
        session.type("u")
        session.wait_until(lambda screen: session.screen.lines()[0].strip() == "één", "the old text")
        return found

    assert any(copies() for _ in range(5)), powershell("Get-Clipboard")
    assert any(pastes() for _ in range(5)), session.picture()
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_copies_to_other_programs(iv, folder):
    if WINDOWS:
        return
    (folder / "a.txt").write_text("één two\n")
    session = Session(iv, ["a.txt"], folder, variables=variables_with_clipboard(folder))
    session.wait_for("één two")
    session.type('"+yw')
    wait_for_text(folder / "clipboard", "één ")
    # The next copy doesn't wait for what the first one has left behind.
    session.type('"+yy')
    wait_for_text(folder / "clipboard", "één two\n")
    session.type(":q\r")
    assert session.exit_code() == 0
    # Both copies, so that nothing writes into the folder when it is deleted.
    wait_for_text(folder / "left-behind", "alive\nalive\n")


def test_pastes_from_other_programs(iv, folder):
    """What was copied elsewhere a moment ago, and not what iv had before."""
    if WINDOWS:
        return
    (folder / "a.txt").write_text("")
    session = Session(iv, ["a.txt"], folder, variables=variables_with_clipboard(folder))
    session.wait_for("NORMAL")
    for text in ["first ", "second "]:
        (folder / "clipboard").write_text(text)
        session.type('"+p')
        session.wait_for(text.strip())
    (folder / "clipboard").write_text("third")
    session.type("A\x12+!\x1b")
    session.wait_for("first second third!")
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_says_if_nothing_can_be_copied(iv, folder):
    """Terminals of GNOME say who they are, and ignore what iv asks of them."""
    if platform.system() != "Linux":
        return
    (folder / "a.txt").write_text("one two\n")
    (folder / "programs").mkdir()
    variables = {"PATH": str(folder / "programs"), "DISPLAY": ":99", "VTE_VERSION": "8400"}
    session = Session(iv, ["a.txt"], folder, variables=variables)
    session.wait_for("one two")
    session.type('"+yy')
    session.wait_for("needs the package xclip")
    session.type('"+p')
    session.wait_until(lambda screen: screen.lines()[:2] == ["one two", "one two"], "the line twice")
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_copies_in_tmux_with_its_usual_settings(iv, folder):
    """tmux ignores what programs in it send to the clipboard, unless somebody has changed its settings."""
    tmux = shutil.which("tmux")
    version = subprocess.run([tmux, "-V"], capture_output=True, text=True).stdout.split()[-1] if tmux else "0"
    # Older ones don't know how to give the text to the terminal.
    if tuple(int("".join(filter(str.isdigit, part)) or 0) for part in version.split(".")) < (3, 2):
        return
    (folder / "a.txt").write_text("one two\n")
    socket = str(folder / "tmux")
    session = Session(tmux, ["-S", socket, "-f", "/dev/null", "new", f"{iv} a.txt"], folder, variables={"SSH_TTY": "/dev/pts/9"})
    session.wait_for("one two")
    session.type('"+yw')
    end = time.time() + 10
    # "one " in the code for the clipboard. tmux leaves the name of the clipboard out.
    while b"\x1b]52;;b25lIA==" not in session.last_output:
        assert time.time() < end, session.picture()
        time.sleep(0.02)
        session.read_what_is_there()
    subprocess.run([tmux, "-S", socket, "kill-server"], check=True)


def test_shows_for_a_moment_what_was_copied(iv, folder):
    """Nobody presses another key, so iv has to take the colour away by itself."""
    (folder / "a.txt").write_text("one two\n")
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text('iv.opt.theme = "nord"')
    session = Session(iv, ["a.txt"], folder, variables={"COLORTERM": "truecolor", **variables_with_clipboard(folder)})
    session.wait_for("one two")
    copied, plain = b"48;2;102;97;86mone", b"48;2;46;52;64mone"
    session.read_what_is_there()
    session.last_output = b""
    session.type("yiw")
    session.wait_until(lambda _: copied in session.last_output, "another colour behind what was copied")
    session.wait_until(lambda _: plain in session.last_output.split(copied)[-1], "the colour from before")
    session.type(":q\r")
    assert session.exit_code() == 0
