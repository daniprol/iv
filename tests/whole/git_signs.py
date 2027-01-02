"""Git signs in files of a real repository."""

import os
import subprocess

from session import Session
from terminals import WINDOWS

TEXT = "".join(f"line {number}\n" for number in range(1, 21))


def git(folder, *arguments):
    """Runs Git without the settings of whoever runs the tests."""
    environment = {"PATH": os.environ["PATH"], "HOME": str(folder), "GIT_CONFIG_NOSYSTEM": "1"}
    settings = ["-c", "user.name=Ada", "-c", "user.email=ada@example.com"]
    return subprocess.run(
        ["git", *settings, *arguments], cwd=folder, env=environment, check=True, capture_output=True
    ).stdout.decode()


def open_committed(iv, folder, text=TEXT, name="a file.txt"):
    """Opens a file that is the same as in the last commit, in a folder inside a repository."""
    inner = folder / "inner"
    inner.mkdir()
    (inner / name).write_bytes(text.encode())
    git(folder, "init", "-q")
    git(folder, "add", "inner")
    git(folder, "commit", "-qm", "Add the file\n\nIt has some lines.")
    session = Session(iv, [f"inner/{name}"], folder)
    # There is room for signs as soon as iv knows that Git has this file.
    session.wait_until(lambda screen: screen.lines()[0].startswith(f"  {text[:3]}"), "room for signs")
    return session, inner / name


def wait_for_signs(session, signs):
    """`signs` are those of the first lines, such as ` ┃ ▁`."""
    session.wait_until(
        lambda screen: "".join(line[:1] for line in screen.lines()[: len(signs)]) == signs, f"the signs {signs!r}"
    )


def quit_without_saving(session):
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_signs_follow_the_text(iv, folder):
    session, _ = open_committed(iv, folder)
    session.type("onew\x1b")
    wait_for_signs(session, " ┃  ")
    session.type("jjx")
    wait_for_signs(session, " ┃ ┇ ")
    session.type("jjdd")
    wait_for_signs(session, " ┃ ┇▁ ")
    session.type("uuu")
    wait_for_signs(session, "     ")
    session.type("ggdd")
    wait_for_signs(session, "▔  ")
    quit_without_saving(session)


def test_goes_to_changes_and_shows_them(iv, folder):
    session, _ = open_committed(iv, folder)
    session.type("jx5jx5jdd")
    wait_for_signs(session, " ┇    ┇   ▁ ")
    session.type("gg]c]c")
    session.wait_for("Change 2 of 3")
    session.wait_for("  7:1")
    session.type(":gitpreview\r")
    session.wait_for("- line 7")
    session.wait_for("+ ine 7")
    # The next key closes the box and does what it always does.
    session.type("]c]c")
    session.wait_for("Change 1 of 3")
    session.type("[c")
    session.wait_for("Change 3 of 3")
    assert "- line 7" not in session.screen.text()
    quit_without_saving(session)


def test_stages_and_restores(iv, folder):
    """Also right after typing, when iv doesn't know yet what has changed."""
    session, file = open_committed(iv, folder)
    session.type("xGx:gitstage\r")
    session.wait_for("Staged 1 change.")
    wait_for_signs(session, "┇ ")
    session.wait_until(lambda screen: "┇" not in "".join(screen.lines()[1:-2]), "only one sign")
    assert "+ine 20" in git(folder, "diff", "--cached")
    assert "+ine 1\n" not in git(folder, "diff", "--cached")
    # iv has changed the index, and not the file.
    assert file.read_text() == TEXT
    session.type("gg:gitrestore\r")
    session.wait_for("Restored 1 change.")
    wait_for_signs(session, "  ")
    session.type("x")
    wait_for_signs(session, "┇ ")
    # One step for the key and one for the command.
    session.type("uu")
    session.wait_until(lambda screen: screen.lines()[0] == "┇ ine 1", "the change again")
    session.type(":gitstage!\r")
    wait_for_signs(session, "  ")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert git(folder, "diff") == ""


def test_notices_what_others_do_with_git(iv, folder):
    session, _ = open_committed(iv, folder)
    session.type("x:w\r")
    # The sign is there before the file is saved.
    session.wait_for("Saved ")
    wait_for_signs(session, "┇ ")
    git(folder, "commit", "-qam", "Change a line")
    wait_for_signs(session, "  ")
    git(folder, "rm", "-q", "--cached", "inner/a file.txt")
    session.wait_until(lambda screen: screen.lines()[0].startswith("ine 1"), "no room for signs")
    session.type(":gitblame\r")
    session.wait_for("Git doesn't know this file.")
    # So it is a new one, and can be added again.
    session.type(":gitstage\r")
    session.wait_for("Staged this new file.")
    session.wait_until(lambda screen: screen.lines()[0].startswith("  ine 1"), "room for signs")
    quit_without_saving(session)


def test_shows_the_commit_of_a_line(iv, folder):
    session, _ = open_committed(iv, folder)
    session.type("onew\x1bj:gitblame\r")
    session.wait_for("It has some lines.")
    session.wait_for("Ada, ")
    session.type("k:gitblame\r")
    session.wait_for("isn't in a commit yet")
    quit_without_saving(session)


def test_works_with_windows_line_ends(iv, folder):
    """And without a newline at the end, and with a name that Git could take for something else."""
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text("iv.opt.fixendofline = false")
    session, _ = open_committed(iv, folder, "öne\r\ntwo\r\nthree", "ö [a].txt" if WINDOWS else "ö *.txt")
    session.type("jxGAend\x1b")
    wait_for_signs(session, " ┇┇")
    session.type(":gitblame\r")
    session.wait_for("isn't in a commit yet")
    session.type("gg:gitblame\r")
    session.wait_for("Add the file")
    session.type(":gitstage!\r")
    session.wait_for("Staged 1 change.")
    wait_for_signs(session, "   ")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert git(folder, "diff") == ""


def test_says_when_git_refuses(iv, folder):
    session, _ = open_committed(iv, folder)
    (folder / ".git/index.lock").touch()
    session.type("x:gitstage\r")
    session.wait_for("Git says: ")
    quit_without_saving(session)


def test_needs_no_repository(iv, folder):
    (folder / "a.txt").write_text("one\n")
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("one")
    session.type("]c:gitstage\r")
    session.wait_for("Git doesn't know this file.")
    assert session.screen.lines()[0] == "one"
    # A new repository counts from the next time that the file is saved.
    git(folder, "init", "-q")
    git(folder, "add", "a.txt")
    session.type("x:w\r")
    wait_for_signs(session, "┇")
    quit_without_saving(session)


def test_works_on_selected_lines(iv, folder):
    """A keymap runs the command while the lines are still selected."""
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text("iv.keymap.set('x', 'S', function() iv.cmd('gitstage') end)\n")
    session, _ = open_committed(iv, folder)
    session.type("xjjxjjx")
    wait_for_signs(session, "┇ ┇ ┇ ")
    session.type("ggvjjS")
    session.wait_for("Staged 2 changes.")
    wait_for_signs(session, "    ┇ ")
    # Still in Visual mode.
    session.type("\x1b")
    quit_without_saving(session)
