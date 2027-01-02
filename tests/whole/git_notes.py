"""`:gitnotes`: notes that somebody writes in a review, and the coding agent in a terminal that gets them."""

import json

from ctl import ctl, sockets, start as start_listening
from git_review import make_repository, quit_without_saving, start
from git_signs import git
from session import Session

LEAVE = "\x1c\x0e"

# It understands pastes, as real ones do, and writes down everything that it gets until somebody presses Enter.
AGENT = r"""
import os, sys, termios, tty
tty.setraw(0)
os.write(1, b"\x1b[?2004h\x1b]2;\xe2\x9c\xb3 Claude Code\x07agent is ready\r\n")
got = b""
while not got.replace(b"\x1b[201~", b"").endswith(b"\r") or got.count(b"\x1b[200~") != got.count(b"\x1b[201~"):
    got += os.read(0, 65536)
with open(sys.argv[1], "wb") as file:
    file.write(got)
os.write(1, b"agent has it\r\n")
os.read(0, 1)
"""


def start_agent(session, folder):
    (folder / "agent.py").write_text(AGENT)
    session.type(f":split\r:terminal python3 '{folder / 'agent.py'}' '{folder / 'got.txt'}'\r")
    session.wait_for("agent is ready")
    session.wait_for("Claude Code")
    session.type(LEAVE + ":wincmd p\r")


def test_an_agent_gets_three_notes_in_one_go(iv, folder):
    work = make_repository(folder)
    session = start(iv, work)
    session.wait_for("NORMAL")
    start_agent(session, folder)
    session.type(":gitreview\r")
    session.wait_for("5 changes in 4 files")
    # Everything that somebody types at once, without waiting.
    session.type("/value5 = 55\r gnWhy 55?\r")
    session.wait_for("┃ Why 55?")
    session.type("/value19\rVj gnWhere is 20?\r")
    session.wait_for("┃ Where is 20?")
    session.type("/three\r gnA | and a 'quote'\r")
    session.wait_for("3 notes")
    session.type(" ga")
    session.wait_for("3 notes typed here")
    session.type("\r")
    session.wait_for("agent has it")
    got = (folder / "got.txt").read_bytes().decode()
    assert got.startswith("\x1b[200~") and got.endswith("\x1b[201~\r"), repr(got)
    assert got[6:-7].replace("\r\n", "\n").replace("\r", "\n") == (
        "Please go through these 3 notes from my review:\n\n"
        "a.txt:3\n> three\nA | and a 'quote'\n\n"
        "src/cart.txt:5\n> let value5 = 55\nWhy 55?\n\n"
        "src/cart.txt:19-20\n> let value19 = 19\n> let value21 = 21\nWhere is 20?\n"
    )
    # Neither the files nor Git know of the notes.
    assert "Why" not in git(work, "status", "--porcelain") + (work / "src" / "cart.txt").read_text()
    session.type(LEAVE + ":wincmd p\r")
    session.wait_for("Why 55?  (sent)")
    # The agent changes one of the lines, and that note is done.
    path = work / "src" / "cart.txt"
    path.write_text(path.read_text().replace("value5 = 55", "value5 = 5"))
    session.wait_until(lambda screen: "Why 55?" not in screen.text() and "Where is 20?" in screen.text(), "the end of a note")
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_notes_are_there_the_next_time(iv, folder):
    work = make_repository(folder)
    for number in range(2):
        session = Session(iv, ["a.txt"], work, variables={"HOME": str(folder), "XDG_STATE_HOME": str(folder / "state")})
        session.wait_for("three")
        if number == 0:
            session.type("2G:gitnote Number two\r")
            session.wait_for("┃ Number two")
            session.type(":q\r")
            assert session.exit_code() == 0
            assert json.loads((work / ".git" / "iv-notes.json").read_text())["notes"][0]["text"] == "Number two"
            # Somebody puts a line in front of it meanwhile.
            (work / "a.txt").write_text("zero\none\ntwo\nthree\n")
        else:
            session.wait_for("┃ Number two")
            lines = session.screen.lines()
            at = next(i for i, line in enumerate(lines) if "Number two" in line)
            assert lines[at - 1].endswith("two"), session.picture()
            session.type(" gN")
            session.wait_for("a.txt:3")
            session.type("\x18")
            session.wait_until(lambda screen: "Number two" not in screen.text().replace("gone: Number two", ""), "no note")
            # Without `!`, iv waits until the file has it.
            session.type(":qa\r")
            assert session.exit_code() == 0
    assert json.loads((work / ".git" / "iv-notes.json").read_text() or '{"notes":[]}')["notes"] == []


def test_an_agent_asks_for_notes(iv, folder):
    """Also one that runs somewhere else. Its paths are as seen from where it is."""
    work = make_repository(folder)
    with sockets() as variables:
        variables = {"HOME": str(folder), "XDG_STATE_HOME": str(folder / "state"), **variables}
        session = start_listening(iv, work, ["src/cart.txt"], variables)
        session.wait_for("value5")
        assert ctl(iv, work, variables, "notes") == (0, "", "There are no notes.\n")
        session.type("5G:gitnote Why 55?\r")
        session.wait_for("┃ Why 55?")
        expected = "cart.txt:5\n> let value5 = 55\nWhy 55?\n"
        assert ctl(iv, work, variables, "notes") == (0, "src/" + expected, "")
        session.wait_for("An agent has read 1 note.")
        session.wait_for("Why 55?  (sent)")
        assert ctl(iv, work / "src", variables, "notes") == (0, expected, "")
        session.type(":qa\r")
        assert session.exit_code() == 0
