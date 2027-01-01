"""Files as people have them: other encodings, large ones, and some that other programs change. Run by tools/check.sh."""

import os
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "tools"))
from session import Session  # noqa: E402


def keeps_encoding_and_line_ends(iv, folder):
    """Typing one letter changes that letter in the file, and nothing else."""
    for encoding, mark in [("latin-1", b""), ("utf-16-le", b"\xff\xfe"), ("utf-16-be", b"\xfe\xff"), ("utf-8", b"\xef\xbb\xbf")]:
        file = folder / "old.txt"
        file.write_bytes(mark + "café\r\nzwei\r\n".encode(encoding))
        session = Session(iv, [str(file)], folder)
        session.wait_for("café")
        session.type("ix\x1b:wq\r")
        assert session.exit_code() == 0
        assert file.read_bytes() == mark + "xcafé\r\nzwei\r\n".encode(encoding)


def follows_other_programs(iv, folder):
    """A change by another program shows up. With own edits, iv asks, and `:w` doesn't replace the change."""
    file = folder / "a.txt"
    file.write_text("one")
    session = Session(iv, [str(file)], folder)
    session.wait_for("one")
    file.write_text("two and more")
    session.wait_for("two and more")
    session.type("imine \x1b")
    session.wait_for("mine")
    file.write_text("three, by somebody else")
    session.wait_for("Another program has changed")
    session.type(":w\r")
    session.wait_for("Another program has changed")
    assert file.read_text() == "three, by somebody else"
    session.type(":e!\r")
    session.wait_for("Loaded")
    session.type(":q\r")
    assert session.exit_code() == 0


def protects_write_protected_files(iv, folder):
    if os.geteuid() == 0:
        return  # Nothing is protected from root.
    file = folder / "a.txt"
    file.write_text("old")
    file.chmod(0o440)
    session = Session(iv, [str(file)], folder)
    session.wait_for("old")
    session.type("ix\x1b:w\r")
    session.wait_for("write-protected")
    session.type(":wq!\r")
    session.exit_code()


def opens_large_files(iv, folder):
    """The first lines are there at once, and the end a moment later."""
    file = folder / "large.txt"
    line = "the quick brown fox jumps over the lazy dog, line 0000000\n"
    file.write_text("FIRST\n" + line * 1_700_000)
    session = Session(iv, [str(file)], folder)
    first = session.wait_for("FIRST")
    session.type("iLAST\x1b")
    session.wait_for("LAST")
    print(f"   100 MB: first lines after {first * 1000:.0f} ms, first letter typed after "
          f"{(time.perf_counter() - session.started) * 1000:.0f} ms")
    session.type(":q!\r")
    assert session.exit_code() == 0


def recovery_files(folder):
    return [file for file in (folder / "state/iv/recovery").glob("*/*") if file.name != "lock"]


def wait_until(condition, seconds=5):
    end = time.perf_counter() + seconds
    while not condition():
        assert time.perf_counter() < end, "It did not happen."
        time.sleep(0.02)


def brings_text_back_after_a_crash(iv, folder):
    """Kills iv, and closes its terminal. Both times the text is there again, with and without a file."""
    file = folder / "a.txt"
    file.write_text("one\n")
    for arguments in [[str(file)], []]:
        for end in [Session.crash, Session.close_terminal]:
            session = Session(iv, arguments, folder)
            session.wait_for("one" if arguments else "[no name]")
            session.type("iFIRST ")
            wait_until(lambda: recovery_files(folder))
            session.type("SECOND ")
            session.wait_for("SECOND")
            if end is Session.crash:
                # A crash may take what was typed in the last second.
                wait_until(lambda: recovery_files(folder)[0].read_text().count("added") == len("SECOND "))
            end(session)
            session = Session(iv, arguments, folder)
            session.wait_for("wasn't saved when iv crashed")
            session.type(":recover\r")
            session.wait_for("FIRST SECOND")
            session.type(":q!\r")
            assert session.exit_code() == 0
            assert recovery_files(folder) == []
    assert file.read_text() == "one\n"


def leaves_no_recovery_files(iv, folder):
    """Not after saving, and a quick change never makes one."""
    file = folder / "a.txt"
    file.write_text("one")
    session = Session(iv, [str(file)], folder)
    session.wait_for("one")
    session.type("ix\x1b")
    wait_until(lambda: recovery_files(folder))
    session.type(":w\r")
    wait_until(lambda: recovery_files(folder) == [])
    session.type(":q\r")
    assert session.exit_code() == 0
    assert list((folder / "state/iv/recovery").iterdir()) == []


def overwrites_files_that_have_to_stay(iv, folder):
    """A file with two names keeps both, and a file in a folder where nobody may make files can be saved too."""
    closed = folder / "closed"
    closed.mkdir()
    file = closed / "a.txt"
    file.write_text("one, and a bit more")
    other = folder / "other.txt"
    os.link(file, other)
    session = Session(iv, [str(file)], folder)
    session.wait_for("one")
    session.type("iTWO \x1b:w\r")
    wait_until(lambda: other.read_text() == "TWO one, and a bit more")
    other.unlink()
    closed.chmod(0o555)
    session.type("iNOW\x1b:wq\r")
    assert session.exit_code() == 0
    closed.chmod(0o755)
    assert file.read_text() == "TWONOW one, and a bit more"
    assert list((folder / "state/iv/recovery").iterdir()) == []


TESTS = [
    keeps_encoding_and_line_ends, follows_other_programs, protects_write_protected_files, opens_large_files,
    brings_text_back_after_a_crash, leaves_no_recovery_files,
    overwrites_files_that_have_to_stay,
]

if __name__ == "__main__":
    program = os.path.abspath(sys.argv[1])
    for test in TESTS:
        with tempfile.TemporaryDirectory() as folder:
            test(program, Path(folder))
        print(f"ok {test.__name__}")
