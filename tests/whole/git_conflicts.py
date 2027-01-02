"""Conflicts in a real repository, solved without leaving iv."""

import re
import struct
import zlib

from git_signs import git, quit_without_saving
from mouse import mouse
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
    import subprocess, time
    def raw(*a): return subprocess.run(["git", *a], cwd=folder, capture_output=True).stdout
    left = raw("status", "--porcelain")
    about = (left, raw("diff"), raw("ls-files", "--eol"), (folder / "c.txt").read_bytes(), raw("show", "HEAD:c.txt"), raw("ls-files", "--debug", "c.txt"), (folder / "c.txt").stat())
    time.sleep(1)
    assert left == b"", (about, raw("status", "--porcelain"), session.picture())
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


def start_two_branches(folder, name="a.txt", places=(3, 20), ending="\n"):
    """`main` is checked out, and `feat/auth` has changed the same lines."""
    git(folder, "init", "-q", "-b", "main")
    texts = [numbered({n: f"{word} {n}" for n in places}).replace("\n", ending) for word in ["line", "token", "other"]]
    (folder / name).parent.mkdir(exist_ok=True)
    commit(folder, "Start", {name: texts[0]})
    git(folder, "checkout", "-qb", "feat/auth")
    commit(folder, "Add tokens", {name: texts[1]})
    git(folder, "checkout", "-q", "main")
    commit(folder, "Work of others", {name: texts[2]})


def test_a_cherry_pick_in_a_folder_with_a_space(iv, folder):
    """The file has the line ends of Windows, and a click takes a side."""
    start_two_branches(folder, "a folder/é.txt", ending="\r\n")
    git_stops(folder, "cherry-pick", "feat/auth")
    session = start(iv, folder, ["a folder/é.txt"], [])
    session.wait_for("1 main  2 Add tokens  3 both")
    row, line = next((i, line) for i, line in enumerate(session.screen.lines()) if "Conflict 1 of 2" in line)
    session.type(mouse(line.index("Add tokens") + 3, row + 1) + mouse(line.index("Add tokens") + 3, row + 1, is_down=False))
    session.wait_for("1 conflict is left: ]x")
    session.type("u")
    session.wait_for("Conflict 1 of 2")
    session.type("VG g2")
    session.wait_for("No conflict is left in this file.")
    session.type(" gs")
    session.wait_for("Space g C go on with the cherry-pick")
    # Undo brings the conflicts back, and they don't get staged by mistake.
    session.type("u gs")
    session.wait_for("2 conflicts are left in this file.")
    session.type(" gC")
    session.wait_for("é.txt isn't saved.")
    session.type("\x12:w\r")
    session.wait_for("Saved a folder")
    session.type(" gC")
    session.wait_for("The cherry-pick is done.")
    assert git(folder, "log", "-1", "--format=%s") == "Add tokens\n"
    assert git(folder, "show", "HEAD:a folder/é.txt") == git(folder, "show", "feat/auth:a folder/é.txt")
    quit_without_saving(session)


def test_a_stash_that_has_a_conflict(iv, folder):
    """Then nothing is under way, and the conflict itself is all there is."""
    start_two_branches(folder)
    (folder / "a.txt").write_bytes(numbered({3: "mine"}).encode())
    git(folder, "stash", "-q")
    commit(folder, "More", {"a.txt": numbered({3: "more"})})
    git_stops(folder, "stash", "pop")
    session = start(iv, folder, ["a.txt"], [])
    session.wait_for("Conflict 1 of 1")
    session.type("]x g3 gs")
    session.wait_for("Staged a.txt.")
    session.wait_until(lambda screen: "Space g" not in screen.text(), "no row, because nothing is left to do")
    session.type(" gC")
    session.wait_for("There is no merge or rebase to go on with.")
    assert git(folder, "show", ":a.txt") == numbered({3: "more\nmine"})
    quit_without_saving(session)


def test_git_solves_a_conflict_outside(iv, folder):
    """Somebody gives up in a shell. Then iv has the new text, and no rows."""
    start_two_branches(folder)
    git_stops(folder, "merge", "feat/auth")
    session = start(iv, folder, ["a.txt"], [])
    session.wait_for("Conflict 1 of 2  Space g  1 main  2 feat/auth")
    git(folder, "merge", "--abort")
    session.wait_until(lambda screen: "other 3" in screen.text() and "Space g" not in screen.text(), "the text of main")
    session.type("]x")
    session.wait_for("There are no conflicts.")
    quit_without_saving(session)


def test_three_windows(iv, folder):
    """Both sides stand beside the file, and the next file gets them too."""
    start_two_branches(folder)
    git(folder, "checkout", "-q", "feat/auth")
    commit(folder, "Add b", {"b.txt": "two\n"})
    git(folder, "checkout", "-q", "main")
    commit(folder, "Add b too", {"b.txt": "one\n"})
    git_stops(folder, "merge", "feat/auth")
    session = start(iv, folder, ["a.txt"], [])
    session.wait_for("Conflict 1 of 2")
    session.type(" gm")
    # Lines that belong together are at the same height, although only the middle has markers.
    session.wait_until(
        lambda screen: any(line.count("line 4") == 3 for line in screen.lines()), "the same line in three windows"
    )
    # These keys were faster than Git, which has to say what `HEAD` is.
    names = re.compile(r"main .* a\.txt .* feat/auth ")
    session.wait_until(lambda screen: names.search(screen.lines()[-2]), "the names of both sides")
    # Taking a side works from there too.
    session.type("]x\x17l g2")
    session.wait_for("1 conflict is left: ]x")
    session.type(":gittake! 1\r gs")
    session.wait_for("Staged a.txt.")
    session.type("]x")
    session.wait_for("Conflict 1 of 1, and 1 file with conflicts")
    session.wait_until(lambda screen: any("one" in line and "two" not in line for line in screen.lines()), "b.txt")
    session.wait_until(lambda screen: "feat/auth" in screen.lines()[-2], "the sides of b.txt")
    session.type(" gm")
    session.wait_until(lambda screen: "feat/auth" not in screen.lines()[-2], "only the file")
    session.type(" g1 gs")
    session.wait_for("All conflicts are solved  Space g C commit the merge")
    assert git(folder, "show", ":a.txt") == numbered({3: "token 3", 20: "other 20"})
    assert git(folder, "show", ":b.txt") == "one\n"
    quit_without_saving(session)


def test_an_image_that_both_sides_have_changed(iv, folder):
    """It has no lines, so a side is the whole file."""
    def image(colour):
        def part(name, data):
            return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
        header = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
        return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", header) + part(b"IDAT", zlib.compress(b"\0" + colour)) + part(b"IEND", b"")

    def commit_image(message, colour):
        (folder / "logo.png").write_bytes(image(colour))
        git(folder, "add", "logo.png")
        git(folder, "commit", "-qm", message)

    git(folder, "init", "-q", "-b", "main")
    commit_image("Start", b"\0\0\0")
    git(folder, "checkout", "-qb", "feat/logo")
    commit_image("Red", b"\xff\0\0")
    git(folder, "checkout", "-q", "main")
    commit_image("Blue", b"\0\0\xff")
    git_stops(folder, "merge", "feat/logo")
    session = start(iv, folder, ["logo.png"], [])
    session.wait_for("Both sides have changed this image. Space g 1 takes the side of main")
    session.type(" g2")
    session.wait_for("Staged logo.png.")
    session.type(" gC")
    session.wait_for("Merge branch 'feat/logo'")
    session.type(":wq\r")
    session.wait_for("] Merge branch 'feat/logo'")
    assert (folder / "logo.png").read_bytes() == image(b"\xff\0\0")
    assert git(folder, "diff", "HEAD", "feat/logo") == ""
    quit_without_saving(session)
