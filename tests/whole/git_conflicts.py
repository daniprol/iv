"""Conflicts in a real repository, solved without leaving iv."""

from git_signs import git, quit_without_saving
from session import Session


def commit(folder, message, files):
    """`files` are the new texts by their names, and None for one that is deleted."""
    for name, text in files.items():
        if text is None:
            (folder / name).unlink()
        else:
            (folder / name).write_bytes(text.encode())
    git(folder, "add", "--all", *files)
    git(folder, "commit", "-qm", message)


def start(iv, folder, files, arguments):
    for name, value in [("user.name", "Ada"), ("user.email", "ada@example.com")]:
        git(folder, "config", name, value)
    (folder / ".git" / "info" / "exclude").write_text("state\n")
    return Session(iv, [*arguments, *files], folder, columns=100)


def git_stops(folder, *arguments):
    """Runs Git when it is going to stop at a conflict."""
    try:
        git(folder, *arguments)
    except Exception:  # noqa: S110 # Git says so with its exit code.
        return
    raise AssertionError("There was no conflict.")


def numbered(changes, count=30):
    return "".join(f"{changes.get(number, f'line {number}')}\n" for number in range(1, count + 1))


def test_a_rebase_with_five_conflicts(iv, folder):
    """`main` and `feat/auth` change the same five places, in three files and two commits."""
    git(folder, "init", "-q", "-b", "main")
    places = {"a.txt": [3, 20], "b.txt": [5], "c.txt": [1, 29]}
    commit(folder, "Start", {name: numbered({}) for name in places})
    git(folder, "checkout", "-qb", "feat/auth")
    commit(folder, "Add tokens", {name: numbered({n: f"token {n}" for n in places[name]}) for name in ["a.txt", "b.txt"]})
    commit(folder, "Check tokens", {"c.txt": numbered({n: f"check {n}" for n in places["c.txt"]})})
    git(folder, "checkout", "-q", "main")
    commit(folder, "Work of others", {name: numbered({n: f"other {n}" for n in places[name]}) for name in places})
    git(folder, "checkout", "-q", "feat/auth")
    git_stops(folder, "rebase", "main")

    session = start(iv, folder, ["a.txt"], [])
    # In a rebase, the first side is the other branch, and Git calls it HEAD.
    session.wait_for("Conflict 1 of 2  Space g  1 main  2 feat/auth: Add tokens  3 both  0 none")
    session.type("]x")
    session.type(" g2")
    session.wait_for("Took feat/auth: Add tokens. 1 conflict is left: ]x")
    session.type("]x g1")
    session.wait_for("No conflict is left here  Space g s save and stage this file")
    session.type(" gs")
    session.wait_for("This file is staged  ]x 1 file with conflicts left")
    session.type("]x")
    session.wait_for("Conflict 1 of 1, and 1 file with conflicts")
    session.type(" g3")
    session.wait_for("Took both sides")
    session.type(" gC")
    session.wait_for("1 file with conflicts is left")
    session.type(" gs")
    session.wait_for("All conflicts are solved  Space g C go on with the rebase")
    session.type(" gC")
    session.wait_for("Conflict 1 of 2  Space g  1 main  2 feat/auth: Check tokens")
    session.type(":gittake! 2\r gs")
    session.wait_for("All conflicts are solved")
    session.type(" gC")
    session.wait_for("The rebase is done.")
    assert git(folder, "log", "--format=%s") == "Check tokens\nAdd tokens\nWork of others\nStart\n"
    assert git(folder, "show", "HEAD:a.txt") == numbered({3: "token 3", 20: "other 20"})
    assert git(folder, "show", "HEAD:b.txt") == numbered({5: "other 5\ntoken 5"})
    assert git(folder, "show", "HEAD:c.txt") == numbered({1: "check 1", 29: "check 29"})
    assert git(folder, "status", "--porcelain") == ""
    quit_without_saving(session)


def test_a_merge_where_one_side_has_deleted_a_file(iv, folder):
    git(folder, "init", "-q", "-b", "main")
    commit(folder, "Start", {"a.txt": numbered({}), "b.txt": "old\n", "c.txt": "old\n"})
    git(folder, "checkout", "-qb", "clean-up")
    commit(folder, "Clean up", {"a.txt": numbered({2: "clean"}), "b.txt": None, "c.txt": None})
    git(folder, "checkout", "-q", "main")
    commit(folder, "Work", {"a.txt": numbered({2: "work"}), "b.txt": "new\n", "c.txt": "new\n"})
    git_stops(folder, "merge", "clean-up")

    session = start(iv, folder, ["a.txt"], [])
    session.wait_for("1 main  2 clean-up")
    session.type("]x g0")
    session.wait_for("No conflict is left here")
    session.type("u")
    session.wait_for("Conflict 1 of 1")
    session.type(" g2 gs")
    session.wait_for("2 files with conflicts left")
    session.type("]x")
    session.wait_for("has deleted this file  Space g  1 keep it  2 delete it")
    session.type(" g1")
    session.wait_for("Staged b.txt.")
    session.type("]x")
    session.wait_for("c.txt")
    session.wait_for("has deleted this file")
    session.type(" g2")
    session.wait_for("Deleted c.txt.")
    session.type(" gC")
    session.wait_for("Merge branch 'clean-up'")
    session.type(":wq\r")
    session.wait_for("] Merge branch 'clean-up'")
    assert git(folder, "ls-files") == "a.txt\nb.txt\n"
    assert git(folder, "show", "HEAD:a.txt") == numbered({2: "clean"})
    assert git(folder, "log", "-1", "--format=%p").count(" ") == 1
    quit_without_saving(session)
