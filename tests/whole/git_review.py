"""`:gitreview`: all changes of a real repository as one text, to keep or to take back."""

import time

from git_signs import git
from session import Session

CART = "".join(f"let value{number} = {number}\n" for number in range(1, 31))


def make_repository(folder):
    """A repository with everything that can be different from the last commit. No file is code, because a language server that is on
    this computer would start then, and write files of its own."""
    work = folder / "work"
    (work / "src").mkdir(parents=True)
    (work / "src" / "cart.txt").write_bytes(CART.encode())
    (work / "a.txt").write_bytes(b"one\ntwo\n")
    (work / "gone.txt").write_bytes(b"old\n")
    (work / "windows.txt").write_bytes(b"first\r\nsecond\r\n")
    (work / "picture.bin").write_bytes(b"\x00\x01\x02")
    (work / "same.txt").write_bytes(b"the same\n")
    git(work, "init", "-q")
    git(work, "add", ".")
    git(work, "commit", "-qm", "Start")
    (work / "src" / "cart.txt").write_bytes(CART.replace("value5 = 5", "value5 = 55").replace("let value20 = 20\n", "").encode())
    (work / "a.txt").write_bytes(b"one\ntwo\nthree\n")
    (work / "gone.txt").unlink()
    (work / "windows.txt").write_bytes(b"first\r\nlast\r\n")
    (work / "picture.bin").write_bytes(b"\x00\x01\x03")
    (work / "a new file.txt").write_bytes(b"hello\nworld\n")
    return work


def start(iv, work):
    """The home folder, and what iv keeps in it, is next to the repository and not in it."""
    home = work.parent / "home"
    home.mkdir(exist_ok=True)
    return Session(iv, [], work, rows=50, variables={"HOME": str(home), "XDG_STATE_HOME": str(home / "state")})


def review(iv, work):
    session = start(iv, work)
    session.type(":gitreview\r")
    session.wait_for("5 changes in 4 files")
    return session


def quit_without_saving(session):
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_shows_all_changes(iv, folder):
    session = review(iv, make_repository(folder))
    session.wait_for("- let value5 = 5\n")
    text = session.screen.text()
    for line in ["─ gone.txt  deleted ─", "─ picture.bin  not a text ─", "─ a new file.txt  new ─", "- second", "- let value20 = 20"]:
        assert line in text, line
    for line in ["value19 = 19", "value21 = 21", "value8 = 8"]:
        assert line in text, line
    # Nothing that is the same, and the files are in the order of their paths.
    for line in ["value12 ", "same.txt"]:
        assert line not in text, line
    assert text.index("a new file.txt") < text.index("a.txt") < text.index("src/cart.txt") < text.index("windows.txt")
    quit_without_saving(session)


def test_keeps_and_takes_back_until_nothing_is_left(iv, folder):
    work = make_repository(folder)
    git(work, "checkout", "gone.txt", "picture.bin")
    session = review(iv, work)
    # A new file is staged as a whole. Then the cursor is at the next change, so nobody has to go there.
    session.type(":gitstage\r")
    session.wait_for("4 changes in 3 files")
    session.type(":gitstage\r")
    session.wait_for("3 changes in 2 files")
    # This is `value5` in `cart.txt`.
    session.type(":gitrestore\r")
    session.wait_for("2 changes in 2 files")
    session.type(":gitstage\r")
    session.wait_for("1 change in 1 file")
    session.type(":gitstage\r")
    session.wait_for("Nothing is left to review")
    session.type(":w\r")
    session.wait_for("Saved 1 file")
    session.type(":q\r:qa\r")
    assert session.exit_code() == 0
    assert git(work, "diff", "--name-only") == ""
    assert (work / "src" / "cart.txt").read_text() == CART.replace("let value20 = 20\n", "")
    assert git(work, "show", ":windows.txt") == "first\r\nlast\r\n"
    assert git(work, "show", ":a new file.txt") == "hello\nworld\n"


def test_changes_are_edited_on_the_way(iv, folder):
    work = make_repository(folder)
    session = review(iv, work)
    session.type("/value5 = 55\rA // why?\x1b")
    session.wait_for("value5 = 55 // why?")
    session.type(":w\r")
    session.wait_for("Saved 1 file")
    session.type(":gitrestore\r")
    session.wait_for("4 changes in 4 files")
    # What was taken back comes back.
    session.type("u")
    session.wait_for("5 changes in 4 files")
    session.wait_for("value5 = 55 // why?")
    quit_without_saving(session)
    assert "value5 = 55 // why?" in (work / "src" / "cart.txt").read_text()


def test_follows_what_others_do(iv, folder):
    work = make_repository(folder)
    session = review(iv, work)
    # An agent goes on with a file.
    (work / "a.txt").write_bytes(b"one\nTWO\nthree\n")
    session.wait_for("- two")
    session.wait_for("TWO")
    # Somebody commits it in another terminal.
    git(work, "commit", "-qm", "More", "a.txt")
    session.wait_until(lambda screen: "─ a.txt" not in screen.text(), "a review without a.txt")
    # Here, both the file and the index change, and iv can hear of either first.
    git(work, "checkout", "src/cart.txt")
    session.wait_for("2 changes in 2 files")
    time.sleep(1.5)
    session.read_what_is_there()
    assert "2 changes in 2 files" in session.screen.text(), session.picture()
    # New files are there after asking again.
    (work / "b.txt").write_bytes(b"another one\n")
    session.type(":gitreview\r")
    session.wait_for("another one")
    quit_without_saving(session)


def test_says_why_there_is_nothing_to_review(iv, folder):
    (folder / "empty").mkdir()
    session = start(iv, folder / "empty")
    session.type(":gitreview\r")
    session.wait_for("not a git repository")
    quit_without_saving(session)
    work = make_repository(folder)
    git(work, "add", ".")
    session = start(iv, work)
    session.type(":gitreview\r")
    session.wait_for("There is nothing to review")
    quit_without_saving(session)
