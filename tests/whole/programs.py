"""Sends text through other programs, and saves parts of it."""

from session import Session


def test_sends_lines_through_programs(iv, folder):
    file = folder / "a b.txt"
    file.write_text("c\nb\na\n")
    session = Session(iv, [str(file)], folder)
    session.wait_for("b")
    # The keys after it are typed at once, and are for the sorted text.
    session.type(":%!sort\rAx\x1b:r !echo *.txt\r:w\r")
    session.wait_for("Saved")
    assert file.read_text() == "ax\na b.txt\nb\nc\n"
    session.type(":!cat % | tr a-z A-Z\r")
    session.wait_for("AX")
    session.type(":%!ls /nowhere\r")
    session.wait_for("stays as it was")
    session.type(":3,4w part.txt\r")
    session.wait_for("Saved")
    assert (folder / "part.txt").read_text() == "b\nc\n"
    session.type(":w !wc -l\r")
    session.wait_for("4")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_works_while_a_program_runs(iv, folder):
    file = folder / "a.txt"
    file.write_text("one\n")
    session = Session(iv, [str(file)], folder)
    session.wait_for("one")
    session.type(":!sleep 30\rx")
    session.wait_until(lambda screen: screen.lines()[0].strip() == "ne", "the text without o")
    session.type("\x03")
    session.wait_for("Stopped")
    session.type(":%!sleep 30\r")
    session.wait_for("is running")
    session.type("dd\x03x")
    session.wait_until(lambda screen: screen.lines()[0].strip() == "e", "the text without n")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == "e\n"
