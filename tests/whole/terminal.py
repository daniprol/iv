"""A terminal in a window: a program runs in it, and iv stays iv around it."""

import shutil
import time

from session import Session
from terminals import WINDOWS, is_running

LEAVE = "\x1c\x0e"
# In the shell of Git for Windows, `$$` is a number that only its own programs know.
SAY_NUMBER = "cat /proc/$$/winpid" if WINDOWS else "echo $$"


def start(iv, folder, arguments=(), **size):
    """iv, which runs everything in `sh`, whatever somebody uses. There are no others on Windows that understand the lines below."""
    shell = shutil.which("sh") if WINDOWS else "/bin/sh"
    return Session(iv, list(arguments), folder, variables={"SHELL": shell}, **size)


def shell_in(iv, folder, arguments=(), **size):
    """iv with a shell in its window."""
    session = start(iv, folder, arguments, **size)
    session.wait_for("NORMAL")
    session.type(":terminal\r")
    session.wait_for("TERMINAL")
    session.type("PS1='ready> '\r")
    # The shell may have shown its own prompt before, and what has been typed is there too.
    session.wait_until(lambda screen: any(line.endswith("ready>") for line in screen.lines()), "the prompt of the shell")
    return session


def wake_shell(session):
    """After a new size, the shell of Git for Windows often loses the next key, in every terminal. Programs made for Windows don't. So here
    it gets one that nobody misses."""
    if WINDOWS:
        session.type("\r")
        time.sleep(0.2)


def test_runs_a_shell(iv, folder):
    """What it writes is a text, and leaving the shell brings the file back."""
    (folder / "a.txt").write_text("my file\n")
    session = shell_in(iv, folder, ["a.txt"])
    session.type("echo $((20 + 22)) > b.txt; cat b.txt; echo d''one\r")
    session.wait_for("done")
    session.wait_for("42")
    # Searching and copying work there as in every text. `p` in the file puts in what the shell has shown.
    session.type(LEAVE + "?^42\ryyi" + "exit\r")
    session.wait_for("my file")
    session.type("p:wq\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "my file\n42\n"


def test_tells_the_program_its_size(iv, folder):
    session = shell_in(iv, folder, rows=24, columns=80)
    session.type("stty size\r")
    session.wait_for("22 80")
    session.resize(30, 100)
    wake_shell(session)
    session.type("stty size\r")
    session.wait_for("28 100")
    session.type(LEAVE + ":vsplit\ri")
    wake_shell(session)
    session.type("stty size\r")
    session.wait_until(lambda screen: "28 50" in screen.text() or "28 49" in screen.text(), "half of the width")
    session.type(LEAVE + ":qa!\r")
    assert session.exit_code() == 0


def test_tells_the_program_its_new_size_at_once(iv, folder):
    """Nobody has to press a key first."""
    session = start(iv, folder)
    session.wait_for("NORMAL")
    # The shell of Git on Windows only hears of a new size when it looks at its terminal, so there it asks over and over.
    answer = """[ "$(stty size)" = "28 100" ] && stty size""" if WINDOWS else "true"
    session.type(f":terminal trap 'stty size' WINCH; echo ready; while true; do sleep 0.02; {answer}; done\r")
    session.wait_until(lambda screen: screen.lines()[0] == "ready", "the start of the program")
    session.resize(30, 100)
    session.wait_for("28 100")
    session.type(LEAVE + ":qa!\r")
    assert session.exit_code() == 0


def test_puts_the_cursor_where_the_program_has_it(iv, folder):
    session = start(iv, folder)
    session.wait_for("NORMAL")
    session.type(""":terminal printf '\\033[31mred\\033[0m \\033[1mbold\\033[0m\\033[4;7H'; sleep 30\r""")
    session.wait_for("red bold")
    session.wait_until(lambda screen: (screen.row, screen.column) == (3, 6), "the cursor of the program")
    session.type(LEAVE + ":qa!\r")
    assert session.exit_code() == 0


def test_a_program_gets_every_key(iv, folder):
    """Escape and Ctrl-C too, and the mouse if it wants it."""
    session = start(iv, folder)
    session.wait_for("NORMAL")
    session.type(":terminal printf '\\033[?1000h\\033[?1006hready'; stty raw -echo; dd bs=1 count=18 2>/dev/null | od -An -c\r")
    session.wait_for("ready")
    time.sleep(0.2)
    # A click in row 2 and column 5, counted from 1.
    session.type("\x1b[27u\x03x\x1b[A" + "\x1b[<0;5;2M" + "\x1b[<0;5;2m")
    session.wait_for("[ended]")
    shown = " ".join(session.screen.text().split())
    assert "033 003 x 033 [ A 033 [ < 0 ; 5 ; 2 M" in shown, session.picture()
    session.type(":qa\r")
    assert session.exit_code() == 0


def test_stays_until_the_program_has_ended(iv, folder):
    """`:qa` doesn't stop a program that still runs, and `:qa!` does."""
    session = start(iv, folder)
    session.wait_for("NORMAL")
    session.type(f":terminal {SAY_NUMBER}; exec sleep 100\r")
    session.wait_until(lambda screen: screen.lines()[0].isdigit(), "the number of the process")
    process = int(session.screen.lines()[0])
    session.type(LEAVE + ":qa\r")
    session.wait_for("still runs in a terminal")
    assert is_running(process)
    session.type(":qa!\r")
    assert session.exit_code(seconds=5) == 0
    end = time.monotonic() + 5
    while is_running(process):
        assert time.monotonic() < end, "The program runs without iv."
        time.sleep(0.02)


def test_a_closed_terminal_ends_the_program(iv, folder):
    """When somebody closes the window that iv itself runs in, nothing goes on without a screen."""
    session = start(iv, folder)
    session.wait_for("NORMAL")
    session.type(f":terminal {SAY_NUMBER}; sleep 100\r")
    session.wait_until(lambda screen: screen.lines()[0].isdigit(), "the number of the program")
    program = int(session.screen.lines()[0])
    session.close_terminal()
    end = time.monotonic() + 5
    while is_running(program):
        assert time.monotonic() < end, "The program runs without iv."
        time.sleep(0.02)


def test_stays_fast_beside_a_flood(iv, folder):
    """A program that writes without an end, and somebody who types in another window."""
    (folder / "a.txt").write_text("")
    session = start(iv, folder, ["a.txt"])
    session.wait_for("NORMAL")
    session.type(":split\r:terminal yes\r")
    session.wait_for("y\n")
    session.type(LEAVE + "\x17ji")
    session.wait_for("INSERT")
    typed = time.perf_counter()
    session.type("still fast")
    session.wait_for("still fast", seconds=2)
    assert time.perf_counter() - typed < 1
    session.type("\x1b[27u:w\r:qa!\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text().strip() == "still fast"


def test_settings_choose_the_way_out(iv, folder):
    """The example of the help: two Escapes leave the program, and one is for it."""
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text(r'iv.keymap.set("t", "<Esc><Esc>", "<C-\\><C-n>")')
    session = start(iv, folder)
    session.wait_for("NORMAL")
    session.type(":terminal stty raw -echo; echo ready; cat -v\r")
    session.wait_until(lambda screen: screen.lines()[0] == "ready", "the start of the program")
    session.type("a\x1b[27u" + "b")
    session.wait_for("a^[b")
    session.type("\x1b[27u" * 2)
    session.wait_for("NORMAL")
    session.type(":qa!\r")
    assert session.exit_code() == 0
