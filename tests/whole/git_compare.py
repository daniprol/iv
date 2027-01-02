"""Comparing with branches and commits, what is staged, and the history of files and lines, all with a real repository."""

from git_review import CART, quit_without_saving, start
from git_signs import git


def write(work, name, text):
    (work / name).parent.mkdir(parents=True, exist_ok=True)
    (work / name).write_bytes(text.encode())


def commit(work, message):
    git(work, "add", "--all")
    git(work, "commit", "-qm", message)


def make_repository(folder):
    """`feature` has left `main`, and both have gone on since. We are in `feature`, with something that isn't committed."""
    work = folder / "work"
    work.mkdir()
    git(work, "init", "-q", "-b", "main")
    write(work, "src/cart.txt", CART)
    write(work, "gone.txt", "old one\nold two\n")
    write(work, "name.txt", "first\nsecond\nthird\nfourth\n")
    write(work, "picture.bin", "\0\1")
    commit(work, "Start")
    git(work, "tag", "v1")
    git(work, "checkout", "-qb", "feature")
    write(work, "src/cart.txt", CART.replace("value5 = 5", "value5 = 55"))
    commit(work, "Change value5\n\nFive was too little.")
    (work / "gone.txt").unlink()
    git(work, "mv", "name.txt", "other name.txt")
    write(work, "other name.txt", "first\nSECOND\nthird\nfourth\n")
    write(work, "picture.bin", "\0\2")
    commit(work, "Tidy up")
    git(work, "checkout", "-q", "main")
    write(work, "colleague.txt", "from somebody else\n")
    commit(work, "Work of a colleague")
    git(work, "checkout", "-q", "feature")
    write(work, "src/cart.txt", CART.replace("value5 = 5", "value5 = 55").replace("value20 = 20", "value20 = 21"))
    write(work, "new.txt", "brand new\n")
    return work


def test_shows_what_a_branch_has_changed(iv, folder):
    work = make_repository(folder)
    session = start(iv, work)
    session.type(":gitreview main\r")
    session.wait_for("Since main  5 changes in 4 files")
    session.wait_for("- let value20 = 20")
    text = session.screen.text()
    for line in ["─ gone.txt  deleted ─", "old one", "old two", "─ new.txt  new ─", "─ other name.txt  was name.txt ─", "- second", "- let value5 = 5", "─ picture.bin  not a text ─"]:
        assert line in text, line
    # Nobody here has deleted this.
    assert "colleague" not in text
    # These are the files themselves.
    session.type("/SECOND\rcwseconds\x1b:w\r")
    session.wait_for("Saved 1 file")
    assert (work / "other name.txt").read_text() == "first\nseconds\nthird\nfourth\n"
    session.type("do")
    session.wait_for("Since main  4 changes in 3 files")
    quit_without_saving(session)


def test_compares_two_branches_that_nobody_can_change(iv, folder):
    work = make_repository(folder)
    session = start(iv, work)
    session.type(":gitcompare feature main\r")
    session.wait_for("From feature to main  1 change in 1 file")
    session.wait_for("from somebody else")
    session.type("x")
    session.wait_for("This text can't be changed.")
    session.type(":gitcompare main nowhere\r")
    session.wait_for("Git knows no branch, tag or commit main or nowhere here.")
    session.type(":gitcompare --all\r")
    session.wait_for("Git knows no branch, tag or commit --all here.")
    assert "From feature to main" in session.screen.text()
    session.type(":q\r")
    session.wait_until(lambda screen: "From feature" not in screen.text(), "a window without the review")
    quit_without_saving(session)


def test_picks_a_branch_or_two(iv, folder):
    work = make_repository(folder)
    git(work, "stash", "push", "-q", "--message", "Half done")
    session = start(iv, work)
    session.type(" gD")
    session.wait_for("7 of 7")
    text = session.screen.text()
    assert text.index("feature") < text.index("stash@{0}") < text.index("v1") < text.index("Change value5"), session.picture()
    session.type("main\r")
    session.wait_for("Since main  4 changes in 4 files")
    # Tab marks the first one, and Enter takes the second one.
    session.type(" gDv1\t")
    session.wait_for("1 marked")
    session.type("\x15Work of a")
    session.wait_for("Work of a colleague")
    session.type("\x15main\r")
    session.wait_for("From v1 to main  1 change in 1 file")
    # A stash shows what is in it.
    session.type(" gDHalf\r")
    session.wait_for("- let value20 = 20")
    session.wait_for("On feature: Half done")
    quit_without_saving(session)


def test_takes_changes_out_of_the_next_commit(iv, folder):
    work = make_repository(folder)
    write(work, "src/cart.txt", CART.replace("value5 = 5", "value5 = 55").replace("value20 = 20\nlet value21 = 21", "value20 = 1\nlet value21 = 2"))
    write(work, "windows.txt", "one\r\ntwo\r\n")
    git(work, "rm", "-q", "other name.txt")
    git(work, "add", "--all")
    session = start(iv, work)
    session.type(":gitreview staged\r")
    session.wait_for("Staged  4 changes in 4 files")
    session.type("u")
    session.wait_for("Staged  3 changes in 3 files")
    assert git(work, "status", "--short", "new.txt") == "?? new.txt\n"
    # The cursor is at the deleted file now.
    session.type("u")
    session.wait_for("Staged  2 changes in 2 files")
    assert git(work, "status", "--short", "other name.txt") == ' D "other name.txt"\n'
    # Only the second one of two lines.
    session.type("/value21 = 2\rVu")
    session.wait_for("- let value20 = 20\n")
    session.wait_until(lambda screen: "- let value21 = 21" not in screen.text(), "a review without value21")
    assert git(work, "diff", "--cached", "--numstat") == "1\t1\tsrc/cart.txt\n2\t0\twindows.txt\n"
    session.type("/two\rVu")
    session.wait_until(lambda screen: "two" not in screen.text().replace("/two", ""), "a review without the second line")
    assert git(work, "show", ":windows.txt") == "one\r\n"
    assert (work / "windows.txt").read_bytes() == b"one\r\ntwo\r\n"
    session.type("gg]cu:1\r]cu")
    session.wait_for("Nothing is left to review")
    assert git(work, "diff", "--cached") == ""
    quit_without_saving(session)


def test_history_of_a_file_and_a_commit_to_read(iv, folder):
    work = make_repository(folder)
    session = start(iv, work)
    session.type(":e other name.txt\r")
    session.wait_for("SECOND")
    session.type(" gl")
    session.wait_for("History of other name.txt")
    # It had another name before.
    session.wait_for("Start")
    session.wait_for("-second")
    assert "Change value5" not in session.screen.text()
    session.type("\r")
    session.wait_for("Tidy up  2 changes in 2 files")
    for line in ["Commit ", " by Ada, ", "─ gone.txt  deleted ─", "─ other name.txt  was name.txt ─", "- second"]:
        assert line in session.screen.text(), line + session.picture()
    # The cursor is where this file has changed.
    session.type("\r")
    session.wait_until(lambda screen: "deleted" not in screen.text() and "SECOND" in screen.text(), "the file")
    session.type(":gitlog!\r")
    session.wait_for("Change value5")
    session.type("/value5\r\r")
    session.wait_for("Five was too little.")
    session.wait_for("- let value5 = 5")
    # Ctrl-D compares with it, and starts at this file too.
    session.type(":e src/cart.txt\r gl")
    session.wait_for("2 of 2")
    session.type("Start\x04")
    session.wait_for("5 changes in 4 files")
    session.type("dodo")
    session.wait_for("3 changes in 3 files")
    session.type(":w\r")
    session.wait_for("Saved 1 file")
    assert (work / "src/cart.txt").read_text() == CART
    quit_without_saving(session)


def test_leaves_the_history_after_looking_at_a_commit(iv, folder):
    work = make_repository(folder)
    session = start(iv, work)
    session.type(":e src/cart.txt\r")
    session.wait_for("value5")
    for page, title in [(":gitlog!\r", "› History"), (" gg", "Recent commits")]:
        session.type(page)
        session.wait_for(title)
        session.wait_for("Change value5")
        # The same commit twice, and side by side.
        for more in ["", " gt"]:
            session.type("/Change value5\r\r")
            session.wait_for("Five was too little.")
            session.type(more)
            if more:
                session.wait_for(" Before ")
            session.type("q")
            session.wait_for(title)
        # The page closes, and the commit isn't there again.
        session.type("q")
        session.wait_until(lambda screen: "src/cart.txt  " in screen.lines()[-2] and "Five was" not in screen.text(), "the file")
    quit_without_saving(session)


def test_history_of_lines_although_the_file_has_changed(iv, folder):
    work = make_repository(folder)
    write(work, "src/cart.txt", "new above\n" + CART.replace("value5 = 5", "value5 = 55"))
    session = start(iv, work)
    session.type(":e src/cart.txt\r")
    session.wait_for("new above")
    session.type("O// also new\x1b5jVj gl")
    session.wait_for("History of lines 4 to 5 of cart.txt")
    session.wait_for("Change value5")
    session.wait_for("-let value5 = 5")
    session.type("\x1b:2gitlog\r")
    session.wait_for("These lines aren't in a commit yet.")
    session.type(":e new.txt\r")
    session.wait_for("brand new")
    session.type(" gl")
    session.wait_for("This file isn't in a commit yet.")
    quit_without_saving(session)


def test_shows_the_first_commit_and_a_merge(iv, folder):
    work = make_repository(folder)
    git(work, "stash", "push", "-q", "--include-untracked")
    git(work, "merge", "-q", "--no-edit", "main")
    session = start(iv, work)
    session.type(":gitshow\r")
    session.wait_for("Merge branch 'main' into feature  1 change in 1 file")
    session.type(":gitshow v1\r")
    session.wait_for("Start  3 changes in 3 files")
    session.type(":gitshow nowhere\r")
    session.wait_for("Git says: fatal:")
    quit_without_saving(session)
