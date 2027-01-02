"""Two texts side by side that stay in step: `:diffsplit`, a file next to its staged version, and the review in two columns."""

from git_review import CART, make_repository, quit_without_saving
from git_signs import git
from session import Session


def start(iv, work, files, columns=100, rows=30):
    """The home folder, and what iv keeps in it, is next to the folder and not in it."""
    home = work.parent / "home"
    home.mkdir(exist_ok=True)
    return Session(iv, files, work, rows=rows, columns=columns, variables={"HOME": str(home), "XDG_STATE_HOME": str(home / "state")})


def halves(screen):
    """Both windows of each row, without what fills them up."""
    return [tuple(half.rstrip() for half in line.split("│")) for line in screen.lines() if line.count("│") == 1]


def has_rows(*rows):
    """Whether these rows stand below each other."""
    def is_there(screen):
        all_rows = halves(screen)
        return any(all_rows[i:i + len(rows)] == list(rows) for i in range(len(all_rows)))

    return is_there


def test_compares_two_files(iv, folder):
    work = folder / "work"
    work.mkdir()
    lines = [f"line {number}\n" for number in range(1, 61)]
    (work / "old.txt").write_text("".join(lines))
    long = "a long line " * 12
    new = ["first\n", *lines[:29], "line 30, or so\n", long + "\n", *lines[30:49], *lines[50:]]
    (work / "new.txt").write_text("".join(new))
    session = start(iv, work, ["-c", "diffsplit old.txt", "new.txt"])
    session.wait_for("3 differences. ]c goes to the next one")
    session.wait_until(has_rows(("", "+ first"), ("  line 1", "  line 1")), "a new first line")
    # What is the same is folded in both.
    session.wait_until(lambda screen: any(left == right and "⋯" in left for left, right in halves(screen)), "a fold in both windows")
    session.type("]c")
    session.wait_until(has_rows(("- line 30", "+ line 30, or so")), "the changed line")
    session.type("zR/line 50\r")
    session.type("ggG")
    session.wait_until(has_rows(("  line 49", "  line 49"), ("- line 50", ""), ("  line 51", "  line 51")), "the line that is gone")
    # The long line takes several rows, and both windows still end at the same place.
    session.wait_until(has_rows(("  line 60", "  line 60")), "the last line")
    session.type("[cdo")
    session.wait_until(has_rows(("  line 49", "  line 49"), ("  line 50", "  line 50")), "the line that came back")
    session.type("gg]cOtyped\x1b")
    session.wait_until(has_rows(("", "+ typed")), "what somebody has typed")
    session.type(":diffoff!\r")
    session.wait_until(lambda screen: "+ typed" not in screen.text(), "no comparison any more")
    quit_without_saving(session)


def test_shows_the_staged_version_beside_a_file(iv, folder):
    work = make_repository(folder)
    session = start(iv, work, ["src/cart.txt"])
    session.wait_for("let value5 = 55")
    session.type(" gt")
    session.wait_until(has_rows(("- let value5 = 5", "+ let value5 = 55")), "both versions")
    session.wait_until(has_rows(("- let value20 = 20", ""), ("  let value21 = 21", "  let value21 = 21")), "the line that is gone")
    session.type("]c gs")
    session.wait_for("Staged 1 change.")
    session.wait_until(has_rows(("  let value5 = 55", "  let value5 = 55")), "the staged version")
    assert git(work, "show", ":src/cart.txt") == CART.replace("value5 = 5", "value5 = 55")
    session.type(" gt")
    session.wait_until(lambda screen: "│" not in screen.text(), "one window")
    quit_without_saving(session)


def test_reviews_in_two_columns(iv, folder):
    work = make_repository(folder)
    session = start(iv, work, [], columns=170)
    session.type(":gitreview\r")
    session.wait_for("5 changes in 4 files")
    session.wait_until(has_rows(("- let value5 = 5", "+ let value5 = 55")), "both versions")
    session.wait_until(has_rows(("- second", "+ last")), "both versions of the last file")
    session.wait_until(has_rows(("", "+ hello"), ("", "+ world")), "a new file")
    assert "- second" in [left for left, _ in halves(session.screen)]
    # A command at the left is for the lines next to it.
    session.type("]c]c\x17h gs")
    session.wait_for("Staged 1 change.")
    session.wait_for("4 changes in 4 files")
    session.wait_until(lambda screen: "value5 = 5" not in screen.text(), "the staged change is gone on both sides")
    session.type("Gdo")
    session.wait_for("3 changes in 3 files")
    session.type("u")
    session.wait_until(has_rows(("- second", "+ last")), "the change is back")
    # One column has the old lines between the new ones.
    session.type(" gt")
    session.wait_until(lambda screen: "│" not in screen.text() and "- second" in screen.text(), "one column")
    session.type(" gt")
    session.wait_until(has_rows(("- second", "+ last")), "two columns again")
    session.type(":q\r")
    session.wait_until(lambda screen: "│" not in screen.text(), "both columns are closed")
    session.type(":gitreview\r")
    session.wait_until(has_rows(("- second", "+ last")), "two columns from the start")
    session.resize(40, 90)
    session.wait_until(has_rows(("- second", "+ last")), "what somebody has chosen")
    quit_without_saving(session)


def test_goes_back_to_one_column_without_room(iv, folder):
    session = start(iv, make_repository(folder), [], columns=170)
    session.type(":gitreview\r")
    session.wait_until(has_rows(("- second", "+ last")), "two columns")
    session.resize(40, 100)
    session.wait_until(lambda screen: "│" not in screen.text() and "- second" in screen.text(), "one column")
    quit_without_saving(session)
