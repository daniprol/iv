"""What `iv` opens when it starts: several files, a place in a file, a folder, and a text from a pipe."""

import os
import shlex
import shutil
import signal
import time

from session import Session
from terminals import WINDOWS


def start(iv, folder, *arguments):
    return Session(iv, list(arguments), folder)


def start_in_shell(iv, folder, line, shell="/bin/sh"):
    """Runs a line of a shell, in which `iv` is the program to test."""
    if WINDOWS:
        return Session(os.environ["ComSpec"], ["/c", line.replace("iv", str(iv))], folder)
    return Session(shell, ["-c", line.replace("iv", shlex.quote(str(iv)))], folder)


def quit(session):
    session.type(":qa!\r")
    assert session.exit_code() == 0


def write_numbers(folder):
    (folder / "numbers.txt").write_text("".join(f"line {i}\n" for i in range(1, 101)))


def test_goes_to_a_place_in_the_file(iv, folder):
    write_numbers(folder)
    for arguments in [["+50", "numbers.txt"], ["numbers.txt", "+50"], ["numbers.txt:50"], ["numbers.txt:50:"], ["+/line 50", "numbers.txt"]]:
        session = start(iv, folder, *arguments)
        session.wait_for("50:1")
        quit(session)
    session = start(iv, folder, "numbers.txt:50:3")
    session.wait_for("50:3")
    quit(session)


def test_a_file_can_look_like_a_place(iv, folder):
    (folder / "a.txt").write_text("the wrong one")
    (folder / "a.txt:3").write_text("the right one")
    session = start(iv, folder, "a.txt:3")
    session.wait_for("the right one")
    quit(session)


def test_opens_several_files(iv, folder):
    for name in ["one", "two", "three"]:
        (folder / f"{name}.txt").write_text(f"this is {name}")
    session = start(iv, folder, "one.txt", "two.txt", "three.txt")
    session.wait_for("this is one")
    session.type("]b")
    session.wait_for("this is two")
    session.type("]b")
    session.wait_for("this is three")
    quit(session)


def test_runs_commands_in_the_first_file(iv, folder):
    (folder / "a.txt").write_text("old")
    session = start(iv, folder, "-c", "s/old/new/", "a.txt", "-c", "wq")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "new\n"


def test_shows_the_tree_of_a_folder(iv, folder):
    """And with an option, a list of all files."""
    (folder / "src/lib").mkdir(parents=True)
    (folder / "src/lib/deep.txt").write_text("found it")
    session = start(iv, folder, "src")
    session.wait_for("▶ lib")
    session.wait_for("finds a file here")
    session.type("\r")
    session.wait_for("deep.txt")
    session.type("j\r")
    session.wait_for("found it")
    session.type(":qa\r")
    assert session.exit_code() == 0
    session = start(iv, folder, "src")
    session.wait_for("▶ lib")
    quit(session)
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text("iv.opt.openfolder = 'files'\n")
    session = start(iv, folder, "src")
    session.wait_for("Files in src")
    session.wait_for("deep.txt")
    session.type("\r")
    session.wait_for("found it")
    quit(session)


def test_starts_without_settings(iv, folder):
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text("iv.opt.number = true\n")
    (folder / "a.txt").write_text("some text")
    session = start(iv, folder, "--clean", "a.txt")
    session.wait_for("some text")
    assert session.screen.lines()[0].startswith("some text"), session.picture()
    quit(session)


def test_takes_a_text_from_a_pipe(iv, folder):
    """The keys still come from the terminal, and nobody loses the text by mistake."""
    # On Windows, `echo` also writes the blank before the `|`.
    for line in ["echo from a pipe| iv -", "echo from a pipe| iv"]:
        session = start_in_shell(iv, folder, line)
        session.wait_for("from a pipe")
        session.type(":q\r")
        session.wait_for("isn't saved")
        session.type("A!\x1b:w kept.txt\r")
        session.wait_for("Saved")
        quit(session)
        assert (folder / "kept.txt").read_text() == "from a pipe!\n"
        (folder / "kept.txt").unlink()


def test_goes_back_to_the_shell(iv, folder):
    """With Ctrl-Z. Also if the text came from a pipe, because then iv has to find the terminal again."""
    # Some programs that run tests ignore this signal, and then iv would too.
    signal.signal(signal.SIGTSTP, signal.SIG_DFL)
    (folder / "a.txt").write_text("some text")
    # On macOS, bash and zsh don't run the rest of such a line after Ctrl-Z, whatever program it was. dash does.
    shell = shutil.which("dash") or "/bin/sh"
    for line in ["iv a.txt", "echo some text | iv"]:
        # `read` waits for Enter. Otherwise iv could cover the word again before we have seen it.
        session = start_in_shell(iv, folder, "set -m; " + line + "; echo back; read answer; fg >/dev/null; echo end", shell)
        session.wait_for("some text")
        # iv starts Git now. If Ctrl-Z comes in the same thousandth of a second, Linux stops the two halfway, and the shell
        # never hears of it. Nobody types that fast.
        time.sleep(0.5)
        session.type("\x1a")
        session.wait_for("back")
        session.type("\r")
        session.wait_for("some text")
        session.resize(20, 70)
        session.type("ihello ")
        session.wait_for("hello some text")
        session.type("\x1b:q!\r")
        session.wait_for("end")


def test_an_empty_input_is_an_empty_text(iv, folder):
    (folder / "a.txt").write_text("some text")
    nothing = os.devnull
    session = start_in_shell(iv, folder, f"iv a.txt < {nothing}")
    session.wait_for("some text")
    session.type(":e b.txt\r:q\r")
    assert session.exit_code() == 0
    session = start_in_shell(iv, folder, f"iv < {nothing}")
    session.wait_for("1:1")
    session.type(":q\r")
    assert session.exit_code() == 0
