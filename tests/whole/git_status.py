"""The status page of Git in a real repository: what it shows, what its keys do, and what :gitundo brings back."""

import os
import time

from git_signs import git
from session import Session

COMMITTED = {"src/main.ts": "one\ntwo\nthree\n", "docs/read me.md": "# Read\n", "old.txt": "old\n"}


def make_repository(folder):
    """A repository where one file is staged, and four others are different in other ways. iv keeps its own files next to it."""
    project = folder / "harbor"
    for name, text in COMMITTED.items():
        write(project, name, text)
    git(project, "init", "-q", "-b", "main")
    git(project, "config", "user.name", "Ada")
    git(project, "config", "user.email", "ada@example.com")
    git(project, "config", "core.autocrlf", "false")
    git(project, "add", ".")
    git(project, "commit", "-qm", "Begin")
    return project


def write(project, name, text):
    path = project / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())


def change_files(project):
    write(project, "src/main.ts", "one\nTWO\nthree\nfour\n")
    write(project, "docs/read me.md", "# Read\n\nMore.\n")
    write(project, "src/new.ts", "new\n")
    (project / "old.txt").unlink()
    write(project, "staged.ts", "staged\n")
    git(project, "add", "staged.ts")


def state_of(project):
    """Everything that somebody could lose."""
    files = {path.relative_to(project).as_posix(): path.read_bytes() for path in project.rglob("*") if path.is_file() and ".git" not in path.parts}
    return files, git(project, "status", "--porcelain=v2", "--branch"), git(project, "ls-files", "--stage"), git(project, "for-each-ref")


def open_status(iv, folder, project, arguments=(), keys=" gg", rows=40, columns=100, path=None):
    """`folder` is for the settings of iv and what it remembers, so that nothing of it is in the repository. In `path` can be more programs."""
    session = Session(iv, list(arguments), project, rows=rows, columns=columns, variables={
        "XDG_CONFIG_HOME": str(folder / "settings"), "XDG_STATE_HOME": str(folder / "state"), "HOME": str(folder),
        "GIT_CONFIG_NOSYSTEM": "1", "PATH": os.pathsep.join([str(path), os.environ["PATH"]] if path else [os.environ["PATH"]]),
    })
    session.type(keys)
    return session


def wait_for_page(session, *texts):
    session.wait_until(lambda screen: all(text in screen.text() for text in texts), f"{texts}")


def files_below(session, title):
    """The names in a section, from the top."""
    names, is_inside = [], False
    for line in session.screen.lines():
        if line.startswith((" ▼ ", " ▶ ")):
            is_inside = title in line
        elif is_inside and line.startswith(("   ▶ ", "   ▼ ")):
            names.append(line[5:].split("  ")[0].rstrip())
    return names


def quit(session):
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_somebody_who_knows_no_git_keys_makes_a_commit(iv, folder):
    """Only with what the screen says: `s stage`, `c commit`, `c what is staged`, and `:wq commits`."""
    project = make_repository(folder)
    change_files(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main", "Not staged  4 files", "Staged  1 file", "Begin", "s stage", "c commit")
    assert files_below(session, "Not staged") == ["docs/read me.md", "old.txt", "src/main.ts", "src/new.ts"], session.picture()
    session.type("ss")
    wait_for_page(session, "Not staged  2 files", "Staged  3 files")
    session.type("c")
    session.wait_for("what is staged")
    session.type("c")
    session.wait_for(":wq commits")
    session.type("iTell more\x1b:wq\r")
    wait_for_page(session, "nothing yet", "Tell more")
    assert git(project, "show", "--name-status", "--format=%s") == "Tell more\n\nM\tdocs/read me.md\nD\told.txt\nA\tstaged.ts\n"
    assert git(project, "status", "--porcelain") == " M src/main.ts\n?? src/new.ts\n"
    quit(session)


def test_stages_and_unstages_single_lines(iv, folder):
    project = make_repository(folder)
    change_files(project)
    session = open_status(iv, folder, project, ["src/main.ts"])
    wait_for_page(session, "Not staged  4 files", "src/main.ts  changed, not staged, 2 lines added and 1 removed")
    session.type("\t")
    session.wait_for("+ four")
    session.type("/+ four\rVs")
    session.wait_for("Staged a part of main.ts.")
    assert git(project, "show", ":src/main.ts") == "one\ntwo\nthree\nfour\n"
    wait_for_page(session, "Staged  2 files")
    session.type("/TWO\rs")
    session.wait_for("Not staged  3 files")
    assert git(project, "show", ":src/main.ts") == "one\nTWO\nthree\nfour\n"
    # Two of the lines go back.
    session.type("/goes into\r/main.ts\r\t")
    session.wait_for("+ TWO")
    session.type("/- two\rVju")
    session.wait_for("A part of main.ts won't be in the next commit.")
    assert git(project, "show", ":src/main.ts") == "one\ntwo\nthree\nfour\n"
    quit(session)


def test_throws_away_and_brings_back(iv, folder):
    project = make_repository(folder)
    change_files(project)
    before = state_of(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  4 files", "1 file  goes")
    session.type("kx")
    session.wait_for("The changes in 4 files are gone. U brings them back.")
    assert git(project, "status", "--porcelain") == "A  staged.ts\n"
    session.type("U")
    session.wait_for("4 files are as they were before.")
    assert state_of(project) == before
    # Only one of two changes, and then the step before that.
    session.type("/new.ts\rx")
    session.wait_for("new.ts is deleted")
    session.type("/main.ts\r\t")
    session.wait_for("+ four")
    session.type("/+ four\rVx")
    session.wait_for("The changes in a part of main.ts are gone")
    assert (project / "src/main.ts").read_bytes() == b"one\nTWO\nthree\n"
    session.type("U")
    session.wait_for("src/main.ts is as it was before.")
    session.type("U")
    session.wait_for("src/new.ts is as it was before.")
    assert state_of(project) == before
    session.type("U")
    session.wait_for("There is nothing that :gitundo could bring back.")
    quit(session)


def test_undo_stops_if_somebody_else_has_gone_on(iv, folder):
    project = make_repository(folder)
    change_files(project)
    session = open_status(iv, folder, project, ["src/main.ts"])
    session.wait_for("src/main.ts  changed")
    session.type("x")
    session.wait_for("The changes in main.ts are gone")
    write(project, "src/main.ts", "from an agent\n")
    session.type("U")
    session.wait_for("src/main.ts has changed since then, so nothing was undone.")
    assert (project / "src/main.ts").read_bytes() == b"from an agent\n"
    quit(session)


def start_conflict(project, operation):
    """Another branch has changed the same line. One of two conflicts is solved already."""
    git(project, "checkout", "-qb", "other")
    write(project, "src/main.ts", "one\nother\nthree\n")
    write(project, "old.txt", "other\n")
    git(project, "commit", "-qam", "Other")
    git(project, "checkout", "-q", "main")
    write(project, "src/main.ts", "one\nmain\nthree\n")
    write(project, "old.txt", "main\n")
    git(project, "commit", "-qam", "Main")
    try:
        git(project, operation, "other")
    except Exception:
        pass
    write(project, "old.txt", "solved\n")
    git(project, "add", "old.txt")


def check_stopping(iv, folder, operation):
    project = make_repository(folder)
    start_conflict(project, operation)
    before = state_of(project)
    session = open_status(iv, folder, project)
    title = "Merge into main" if operation == "merge" else "Rebase of main onto other"
    wait_for_page(session, title, "1 file with conflicts left", "Conflicts  1 file", "Staged  1 file", "C go on  A stop")
    session.type("s")
    session.wait_for("There is a conflict.")
    session.type(":gitabort\r")
    session.wait_for(f"The {operation} is stopped")
    session.wait_until(lambda screen: title not in screen.text() and "Nothing has changed" in screen.text(), "the page without the line at the top")
    assert git(project, "log", "--format=%s", "-1") == "Main\n"
    session.type("U")
    session.wait_for(f"The {operation} goes on where you have stopped it.")
    assert state_of(project) == before
    # Git knows that it is in the middle of it, and can go on.
    write(project, "src/main.ts", "one\nboth\nthree\n")
    git(project, "add", ".")
    git(project, "-c", "core.editor=true", operation, "--continue")
    assert git(project, "status", "--porcelain") == ""
    quit(session)


def test_a_stopped_merge_comes_back(iv, folder):
    check_stopping(iv, folder, "merge")


def test_a_stopped_rebase_comes_back(iv, folder):
    check_stopping(iv, folder, "rebase")


def test_goes_through_a_rebase(iv, folder):
    """Each step with a key that the page shows."""
    project = make_repository(folder)
    start_conflict(project, "rebase")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Rebase of main onto other", "1 file with conflicts left")
    session.type("gg\r")
    session.wait_for("<<<<<<<")
    session.type(" g2 gs")
    session.wait_until(lambda _: git(project, "ls-files", "--unmerged") == "", "the solved file in the index")
    session.type(" gg")
    wait_for_page(session, "Rebase of main onto other", "no conflicts left. C goes on, A stops it")
    session.type("C")
    session.wait_for("The rebase is done.")
    session.wait_until(lambda screen: "Rebase of" not in screen.text(), "the page without the line at the top")
    assert git(project, "log", "--format=%s") == "Main\nOther\nBegin\n"
    assert git(project, "show", "HEAD:src/main.ts") == "one\nmain\nthree\n"
    quit(session)


def leave_list(session, title):
    """Without waiting, a terminal sends Escape and the next key as one: Alt and that key."""
    session.type("\x1b")
    session.wait_until(lambda screen: title not in screen.text(), f"the page without {title}")


def test_shows_commits_and_history(iv, folder):
    project = make_repository(folder)
    change_files(project)
    git(project, "commit", "-qm", "Add a file")
    session = open_status(iv, folder, project, ["src/main.ts"])
    wait_for_page(session, "Add a file", "src/main.ts  changed")
    session.type("l")
    session.wait_for("History of main.ts")
    leave_list(session, "History of main.ts")
    session.type("/Add a\rl")
    session.wait_for("› History")
    session.type("q")
    wait_for_page(session, "Recent commits")
    session.type("D")
    session.wait_for("Compare with")
    leave_list(session, "Compare with")
    session.type("N")
    session.wait_for("notes")
    leave_list(session, "notes")
    session.type("/Add a\r\r")
    session.wait_for("staged.ts")
    session.wait_for("q goes back to the list")
    session.type("q")
    wait_for_page(session, "Recent commits")
    quit(session)


def test_the_same_page_beside_the_code(iv, folder):
    project = make_repository(folder)
    change_files(project)
    session = open_status(iv, folder, project, ["src/main.ts"], keys=" ge")
    wait_for_page(session, " Files   Git ", "main.ts src", "TWO")
    session.type("gt")
    session.wait_for("▼ src")
    session.type("gt")
    session.wait_for("main.ts src")
    # Files open beside it, and it stays.
    session.type("/read me\r\r")
    session.wait_for("More.")
    wait_for_page(session, "read me.md docs")
    session.type(" ge")
    session.type("e")
    session.wait_until(lambda screen: "read me.md docs" not in screen.text(), "the code alone")
    quit(session)


def test_follows_what_others_do(iv, folder):
    project = make_repository(folder)
    session = open_status(iv, folder, project)
    wait_for_page(session, "Nothing has changed since the last commit.")
    write(project, "agent/new.ts", "new\n")
    # Every two seconds, and every 15 on a computer that is busy.
    session.wait_for("agent/new.ts", 30)
    git(project, "add", ".")
    git(project, "commit", "-qm", "By an agent")
    wait_for_page(session, "By an agent", "Nothing has changed")
    quit(session)


def test_says_that_there_is_no_repository(iv, folder):
    project = folder / "plain"
    project.mkdir()
    session = open_status(iv, folder, project)
    session.wait_for("plain isn't in a repository of Git.")
    quit(session)


def test_works_before_the_first_commit(iv, folder):
    project = folder / "harbor"
    write(project, "a.ts", "a\n")
    git(project, "init", "-q", "-b", "main")
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main", "Not staged  1 file")
    session.type("s")
    session.wait_for("Staged a.ts.")
    session.wait_for("Staged  1 file")
    session.type("u")
    session.wait_for("Not staged  1 file")
    session.type("/a.ts\rx")
    session.wait_for("a.ts is deleted")
    session.type("U")
    session.wait_for("a.ts is as it was before.")
    assert (project / "a.ts").read_bytes() == b"a\n"
    quit(session)


def test_opens_with_two_thousand_files(iv, folder):
    project = make_repository(folder)
    # Git on Windows waits for the disk after each file it stages, which took up to half a minute on GitHub's machines.
    git(project, "config", "core.fsync", "none")
    for number in range(2000):
        write(project, f"many/folder {number % 40}/file {number}.ts", f"{number}\n")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  2000 files", "many/folder 0/file 0.ts")
    start = time.perf_counter()
    session.type("G")
    session.wait_for("nothing yet")
    assert time.perf_counter() - start < (2 if os.environ.get("CI") else 0.5)
    session.type("ggs")
    session.wait_for("Staged  2000 files", 45)
    assert len(git(project, "diff", "--cached", "--name-only", "-z").split("\0")) == 2001
    quit(session)
