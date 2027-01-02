"""Uses iv as a person would: opens files, types, saves, quits."""

import stat
import subprocess

from session import Session
from terminals import WINDOWS


def test_edits_and_saves(iv, folder):
    """Typing, saving and quitting. Permissions of the file stay, and a link stays a link."""
    real = folder / "notes.txt"
    real.write_text("one\ntwo\n")
    real.chmod(0o640)
    link = folder / "link.txt"
    link.symlink_to(real)
    session = Session(iv, [str(link)], folder)
    session.wait_for("one")
    session.type("jlihello \x1b")
    session.type(":w\r")
    session.wait_for("Saved")
    session.type(":q\r")
    assert session.exit_code() == 0
    assert real.read_text() == "one\nthello wo\n"
    assert link.is_symlink()
    assert WINDOWS or stat.S_IMODE(real.stat().st_mode) == 0o640


def test_types_faster_than_the_file_loads(iv, folder):
    """All keys arrive at once, before anything is on the screen."""
    file = folder / "fast.txt"
    file.write_text("x")
    session = Session(iv, [str(file)], folder)
    session.type("iabc\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "abcx\n"


def test_makes_a_new_file(iv, folder):
    file = folder / "new.txt"
    session = Session(iv, [str(file)], folder)
    session.wait_for("new file")
    session.type("ié\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "é\n"


def test_runs_settings(iv, folder):
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text(
        "iv.opt.number = true\niv.keymap.set('n', '<C-q>', function() iv.cmd('quit') end)\n"
    )
    file = folder / "a.txt"
    file.write_text("text")
    session = Session(iv, [str(file)], folder)
    session.wait_for("  1 text")
    session.type("\x11")
    assert session.exit_code() == 0


def test_starts_with_broken_settings(iv, folder):
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text("iv.opt.number = true\nnonsense.x = 1\n")
    session = Session(iv, [], folder)
    session.wait_for("init.lua:2:")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_does_not_lose_changes(iv, folder):
    """`:q` stays when something isn't saved, or can't be."""
    file = folder / "a.txt"
    file.write_text("old")
    session = Session(iv, [str(file)], folder)
    session.wait_for("old")
    session.type("inew \x1b:q\r")
    session.wait_for("isn't saved")
    session.type(":w missing/folder/a.txt\r")
    session.wait_for("Can't save")
    session.type(":q!\r")
    assert session.exit_code() == 0
    assert file.read_text() == "old"


def test_needs_a_terminal(iv, _folder):
    result = subprocess.run([iv], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)
    assert result.returncode == 2
    assert "needs a terminal" in result.stderr


def test_plays_macros(iv, folder):
    """This one is longer than what fits between two pictures. What we type meanwhile comes after it."""
    file = folder / "a.txt"
    file.write_text("x\n" * 3000)
    session = Session(iv, [str(file)], folder)
    session.wait_for("x")
    session.type("qa")
    session.wait_for("recording @a")
    session.type("A!\x1bjq5000@aihello\x1b")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "x!\n" * 2999 + "xhello!\n"


def test_types_at_many_cursors(iv, folder):
    file = folder / "a.txt"
    file.write_text("one\ntwo\nthree\nfour\n")
    session = Session(iv, [str(file)], folder)
    session.wait_for("one")
    session.type("QjQj")
    session.wait_for("[3 cursors]")
    session.type("A;\x1b:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "one;\ntwo;\nthree;\nfour\n"


def test_ctrl_c_stops_a_macro(iv, folder):
    """This macro calls itself, and nothing in it ever fails."""
    file = folder / "a.txt"
    file.write_text("x")
    session = Session(iv, [str(file)], folder)
    session.wait_for("x")
    session.type("qaqqaix\x1b@aq@a")
    session.wait_for("xxxxxxxxxx")
    session.type("\x03")
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_opens_the_file_at_the_cursor(iv, folder):
    (folder / "notes").mkdir()
    (folder / "notes/a.txt").write_text("see b.txt:2 and no.txt\n")
    (folder / "notes/b.txt").write_text("four\nfive\n")
    session = Session(iv, ["notes/a.txt"], folder)
    session.wait_for("see b.txt")
    session.type("wgFx")
    session.wait_for("ive")
    session.wait_for("2:1")
    # This is what most terminals send for Ctrl-^ and for Ctrl-6.
    session.type("\x1e")
    session.wait_for("see b.txt")
    session.type("$gf")
    session.wait_for("There is no file no.txt")
    session.type(":e #\r")
    session.wait_for("2:1")
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_goes_back_to_another_file(iv, folder):
    (folder / "a.txt").write_text("one\ntwo\nthree\n")
    (folder / "b.txt").write_text("four\nfive\n")
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("three")
    session.type("jlmA:e b.txt\r")
    session.wait_for("four")
    session.type("\x0f")
    session.wait_for("2:2")
    assert "two" in session.screen.text()
    session.type("gg\t")
    session.type(":e b.txt\r")
    session.wait_for("four")
    session.type("`A")
    session.wait_for("2:2")
    assert "two" in session.screen.text()
    session.type(":qa\r")
    assert session.exit_code() == 0
