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


TESTS = [keeps_encoding_and_line_ends, follows_other_programs, protects_write_protected_files, opens_large_files]

if __name__ == "__main__":
    program = os.path.abspath(sys.argv[1])
    for test in TESTS:
        with tempfile.TemporaryDirectory() as folder:
            test(program, Path(folder))
        print(f"ok {test.__name__}")
