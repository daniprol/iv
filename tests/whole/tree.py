"""The tree of files at the left, on a real disk."""

import os
import time

from git_signs import git
from session import Session

TREE = "\x0e"


def project(folder):
    """A small project, in a folder of its own so that settings and the trash aren't in the tree."""
    root = folder / "shop"
    for name, text in {"src/main.ts": "main\n", "src/lib/money.ts": "money\n", "README.md": "read me\n", "docs/a.md": "a\n"}.items():
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
    return root


def open_tree(iv, folder, *arguments):
    """The tree is open, and the cursor is on the file of the first argument."""
    root = project(folder)
    session = Session(iv, list(arguments), root)
    session.wait_for("NORMAL")
    session.type(TREE)
    session.wait_for("▶ docs")
    return session, root


def quit_all(session):
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_opens_follows_and_closes(iv, folder):
    session, _ = open_tree(iv, folder, "README.md")
    # The one who opens the tree finds the file where they are.
    session.type("ggj\r")
    session.wait_for("a.md")
    session.type("j\r")
    session.wait_for("docs/a.md")
    session.type(":e src/lib/money.ts\r")
    session.wait_for("▼ lib")
    session.type(TREE + TREE)
    session.wait_until(lambda screen: "▼" not in screen.text(), "no tree")
    quit_all(session)


def test_makes_files_and_folders(iv, folder):
    session, root = open_tree(iv, folder, "src/main.ts")
    session.wait_for("▼ src")
    session.type("amonth/day.ts")
    session.wait_for("New file in src")
    session.type("\r")
    session.wait_for("src/month/day.ts")
    assert (root / "src/month/day.ts").read_text() == ""
    # It is open, so this is its text.
    session.type("ihello\x1b:w\r")
    session.wait_for("Saved ")
    assert (root / "src/month/day.ts").read_text().strip() == "hello"
    session.type(TREE + "ggaempty/\r")
    session.wait_for("▶ empty")
    session.wait_for("Created 1 folder.")
    assert (root / "empty").is_dir()
    session.type("u")
    session.wait_for("Delete 1 folder?")
    session.type("y")
    session.wait_until(lambda screen: "empty" not in screen.text(), "the folder is gone")
    assert not (root / "empty").exists()
    quit_all(session)


def test_renames_and_takes_back(iv, folder):
    session, root = open_tree(iv, folder, "src/main.ts")
    session.type("r\x15start")
    session.wait_for("start.ts")
    assert (root / "src/main.ts").exists()
    session.type("\r")
    session.wait_for("Renamed 1 file. u takes it back.")
    assert (root / "src/start.ts").read_text() == "main\n"
    # The open text has the new name too.
    session.wait_for("src/start.ts")
    session.type("u")
    session.wait_for("src/main.ts")
    assert (root / "src/main.ts").exists() and not (root / "src/start.ts").exists()
    # An open folder stays open under its new name.
    session.type("ggjjrcode\x17source\r")
    session.wait_for("▼ source")
    session.wait_for("source/main.ts")
    quit_all(session)


def test_refuses_names_that_are_taken(iv, folder):
    session, root = open_tree(iv, folder, "README.md")
    session.type("aREADME.md\r")
    session.wait_for("README.md exists already.")
    session.type("\x1b")
    session.wait_until(lambda screen: "exists" not in screen.text(), "no name any more")
    assert (root / "README.md").read_text() == "read me\n"
    quit_all(session)


def test_moves_and_copies(iv, folder):
    session, root = open_tree(iv, folder, "README.md")
    session.type("x")
    session.wait_for("p moves README.md there")
    session.type("ggjp")
    session.wait_for("Moved 1 file.")
    assert (root / "docs/README.md").read_text() == "read me\n"
    session.type("yp")
    session.wait_for("README-copy.md")
    assert (root / "docs/README-copy.md").read_text() == "read me\n"
    # Several files at once ask first.
    session.wait_for("Copied 1 file.")
    session.type("Vkd")
    session.wait_for("Delete 2 files?")
    session.type("n")
    session.wait_for("No file has changed.")
    assert (root / "docs/README.md").exists()
    quit_all(session)


def test_deletes_after_a_question(iv, folder):
    session, root = open_tree(iv, folder, "src/main.ts")
    session.type("d")
    session.wait_for("Delete 1 file?")
    assert (root / "src/main.ts").exists()
    session.type("y")
    session.wait_for("Deleted 1 file.")
    assert not (root / "src/main.ts").exists()
    session.type("u")
    session.wait_for("Brought back 1 file.")
    assert (root / "src/main.ts").read_text() == "main\n"
    quit_all(session)


def test_shows_what_git_says(iv, folder):
    root = project(folder)
    (root / ".gitignore").write_text("dist\n")
    (root / "dist").mkdir()
    (root / "dist/main.js").write_text("made\n")
    git(root, "init", "-q", "-b", "trunk")
    git(root, "add", ".")
    git(root, "commit", "-qm", "Start")
    (root / "src/lib/money.ts").write_text("more money\n")
    (root / "docs/new.md").write_text("new\n")
    session = Session(iv, ["README.md"], root)
    session.wait_for("read me")
    session.type(TREE)
    session.wait_for("trunk")

    def has(name, sign):
        session.wait_until(
            lambda screen: any(name in line and line[:32].rstrip().endswith(sign) for line in screen.lines()), f"{sign} next to {name}"
        )

    has("src", "●")
    has("docs", "+")
    (root / "README.md").unlink()
    session.type("H")
    session.wait_until(lambda screen: "dist" not in screen.text(), "no ignored files")
    quit_all(session)


def test_follows_other_programs(iv, folder):
    session, root = open_tree(iv, folder, "README.md")
    (root / "later.txt").write_text("later")
    session.wait_for("later.txt")
    os.remove(root / "later.txt")
    session.wait_until(lambda screen: "later.txt" not in screen.text(), "the file is gone")
    quit_all(session)


def test_works_in_a_narrow_terminal(iv, folder):
    session, _ = open_tree(iv, folder, "src/main.ts")
    for columns in (30, 12, 5, 80):
        session.resize(24, columns)
        time.sleep(0.1)
        session.type("jkaab\x1b")
    session.wait_for("▼ src")
    quit_all(session)
