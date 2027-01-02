"""Push, pull and fetch with a real repository. The server is another repository on the same disk, and a second clone plays a colleague."""

import subprocess

from git_signs import git
from git_status import COMMITTED, make_repository, open_status, quit, wait_for_page, write


def make_server(folder, pushed=True):
    project = make_repository(folder)
    git(folder, "init", "-q", "--bare", "-b", "main", "server.git")
    git(project, "remote", "add", "origin", "../server.git")
    if pushed:
        git(project, "push", "-q", "--set-upstream", "origin", "main")
    return project


def commit(project, name, text, title):
    write(project, name, text)
    git(project, "add", name)
    git(project, "commit", "-qm", title)


def colleague(folder, name="from a colleague.txt", text="theirs\n", branch="main"):
    """Somebody else has pushed a commit."""
    clone = folder / "colleague"
    if not clone.exists():
        git(folder, "clone", "-q", "server.git", "colleague")
    git(clone, "fetch", "-q")
    git(clone, "switch", "-q", branch)
    git(clone, "reset", "-q", "--hard", f"origin/{branch}")
    commit(clone, name, text, "By a colleague")
    git(clone, "push", "-q")


def titles(repository, branch="main"):
    return git(repository, "log", "--format=%s", branch).splitlines()


def refuse_pushes(folder, hook, *lines):
    """A hook of the server or of the repository that says no."""
    path = folder / "hooks" / hook
    path.parent.mkdir(exist_ok=True)
    path.write_bytes(("#!/bin/sh\n" + "".join(f'echo "{line}" >&2\n' for line in lines) + "exit 1\n").encode())
    path.chmod(0o755)
    return path


def test_the_first_push_and_the_next_one(iv, folder):
    project = make_server(folder, pushed=False)
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main", "Begin")
    session.type("p")
    session.wait_for("main, which is new on the server")
    session.type("p")
    session.wait_for("Pushed to origin/main, which is new there.")
    assert titles(folder / "server.git") == ["Begin"]
    commit(project, "a.txt", "a\n", "More")
    wait_for_page(session, "1 to push", "↑")
    session.type("pp")
    session.wait_for("Pushed to origin/main.")
    session.wait_until(lambda screen: "to push" not in screen.text() and "↑" not in screen.text(), "nothing left to push")
    session.type("pp")
    session.wait_for("origin/main has everything already.")
    quit(session)


def test_a_branch_from_main_gets_a_place_of_its_own(iv, folder):
    """Git itself refuses this push, because the branch follows origin/main and has another name."""
    project = make_server(folder)
    git(project, "switch", "-qc", "fix/login", "origin/main")
    commit(project, "a.txt", "a\n", "Fix it")
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  fix/login", "Fix it")
    session.type("pp")
    session.wait_for("Pushed to origin/fix/login, which is new there.")
    assert titles(folder / "server.git", "fix/login") == ["Fix it", "Begin"]
    assert titles(folder / "server.git") == ["Begin"]
    quit(session)


def test_a_refused_push_says_what_to_do(iv, folder):
    for key, expected in [("r", ["Mine", "By a colleague", "Begin"]), ("m", ["Merge remote-tracking branch 'origin/main'", "Mine", "By a colleague", "Begin"])]:
        place = folder / key
        place.mkdir()
        project = make_server(place)
        colleague(place)
        commit(project, "a.txt", "a\n", "Mine")
        session = open_status(iv, place, project)
        wait_for_page(session, "1 to push")
        session.type("pp")
        session.wait_for("origin/main has commits that you don't have, so nothing was pushed.")
        session.wait_for("pull, put your commits on top of them, and push")
        session.type(key)
        session.wait_for("Pushed to origin/main.")
        assert sorted(titles(place / "server.git")) == sorted(expected)
        assert titles(project) == titles(place / "server.git")
        quit(session)


def test_replaces_a_branch_only_as_somebody_has_seen_it(iv, folder):
    project = make_server(folder)
    commit(project, "a.txt", "a\n", "Mine")
    colleague(folder)
    git(project, "fetch", "-q")
    session = open_status(iv, folder, project)
    wait_for_page(session, "1 to push", "1 to pull")
    session.type("pf")
    session.wait_for("origin/main has 1 commit that you don't have. It would be gone there:")
    session.wait_for("By a colleague  (Ada,")
    session.type("n")
    session.wait_until(lambda screen: "would be gone" not in screen.text(), "no question")
    assert titles(folder / "server.git") == ["By a colleague", "Begin"]
    # Meanwhile, there is one more that nobody here has seen.
    session.type("pf")
    session.wait_for("replace it with your branch")
    colleague(folder, "another.txt")
    session.type("y")
    session.wait_for("Somebody has pushed to origin/main since you have looked at it.")
    assert len(titles(folder / "server.git")) == 3
    session.type("l")
    session.wait_for("There are 2 new commits for this branch.")
    session.type("pf")
    session.wait_for("origin/main has 2 commits that you don't have.")
    session.type("y")
    session.wait_for("origin/main is the same as your branch now.")
    assert titles(folder / "server.git") == ["Mine", "Begin"]
    quit(session)


def test_a_missing_password_says_what_to_do(iv, folder):
    project = make_server(folder)
    # Stands for a server that wants a password. Git calls it for an address that begins with `locked::`.
    helper = folder / "bin" / "git-remote-locked"
    helper.parent.mkdir()
    helper.write_bytes(b"#!/bin/sh\n[ \"$GIT_TERMINAL_PROMPT\" = 0 ] && { echo \"fatal: could not read Username for 'https://example.com': terminal prompts disabled\" >&2; exit 128; }\nprintf 'Your password: ' > /dev/tty; read -r answer < /dev/tty; echo \"fatal: $answer is wrong\" >&2; exit 128\n")
    helper.chmod(0o755)
    git(project, "remote", "set-url", "origin", "locked::x")
    git(project, "config", "alias.noop", "version")
    commit(project, "a.txt", "a\n", "Mine")
    session = open_status(iv, folder, project, path=helper.parent)
    wait_for_page(session, "1 to push")
    session.type("pp")
    session.wait_for("origin wants a password or a key, and Git can only ask you for it in a terminal.")
    session.type("t")
    session.wait_for("Your password:")
    session.type("secret\r")
    session.wait_for("secret is wrong")
    session.type("\x1c\x0e:bd!\r")
    quit(session)


def test_a_hook_or_the_server_says_no(iv, folder):
    project = make_server(folder)
    commit(project, "a.txt", "a\n", "Mine")
    hook = refuse_pushes(folder / "server.git", "pre-receive", "main is protected, sorry")
    session = open_status(iv, folder, project)
    wait_for_page(session, "1 to push")
    session.type("pp")
    session.wait_for("origin doesn't take it: main is protected, sorry")
    hook.unlink()
    refuse_pushes(project / ".git", "pre-push", "a test fails")
    session.type("pp")
    session.wait_for("The hook before a push says no: a test fails")
    session.type("n")
    session.wait_for("Pushed to origin/main.")
    assert titles(folder / "server.git") == ["Mine", "Begin"]
    quit(session)


def test_fetches_pulls_and_takes_it_back(iv, folder):
    project = make_server(folder)
    session = open_status(iv, folder, project)
    wait_for_page(session, "Nothing has changed")
    session.type("Ff")
    session.wait_for("There is nothing new for this branch.")
    colleague(folder)
    session.type("Ff")
    session.wait_for("There is 1 new commit for this branch. F p pulls it.")
    wait_for_page(session, "1 to pull")
    session.type("Fp")
    session.wait_for("You have everything from origin/main now.")
    assert titles(project) == ["By a colleague", "Begin"]
    session.type("Fp")
    session.wait_for("There is nothing new.")
    session.type("U")
    session.wait_for("main is as it was before the pull.")
    assert titles(project) == ["Begin"] and not (project / "from a colleague.txt").exists()
    quit(session)


def test_asks_how_both_sides_come_together(iv, folder):
    project = make_server(folder)
    colleague(folder)
    commit(project, "a.txt", "a\n", "Mine")
    session = open_status(iv, folder, project)
    wait_for_page(session, "1 to push")
    session.type("Fp")
    session.wait_for("Both sides have new commits. How shall they come together?")
    session.type("r")
    session.wait_for("You have everything from origin/main now.")
    assert titles(project) == ["Mine", "By a colleague", "Begin"]
    quit(session)


def test_a_pull_keeps_what_is_not_committed(iv, folder):
    project = make_server(folder)
    colleague(folder, "src/main.ts", "zero\n" + COMMITTED["src/main.ts"])
    write(project, "src/main.ts", COMMITTED["src/main.ts"] + "\n\n\nmine\n")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  1 file")
    session.type("Fp")
    session.wait_for("Your changes in src/main.ts are in the way.")
    session.type("z")
    session.wait_for("You have everything from origin/main now.")
    assert (project / "src/main.ts").read_text() == "zero\none\ntwo\nthree\n\n\n\nmine\n"
    quit(session)


def test_a_pull_with_a_conflict_opens_it(iv, folder):
    project = make_server(folder)
    colleague(folder, "src/main.ts", "one\ntheirs\nthree\n")
    commit(project, "src/main.ts", "one\nmine\nthree\n", "Mine")
    session = open_status(iv, folder, project)
    wait_for_page(session, "1 to push")
    session.type("Fm")
    session.wait_for("Conflict 1 of 1")
    session.type(" g1 gs")
    session.wait_for("All conflicts are solved")
    session.type(" gC")
    session.wait_for("Merge remote-tracking branch")
    session.type(":wq\r")
    session.wait_for("] Merge remote-tracking branch")
    assert (project / "src/main.ts").read_text() == "one\nmine\nthree\n"
    quit(session)


def test_without_a_server_or_a_branch(iv, folder):
    project = make_repository(folder)
    session = open_status(iv, folder, project, ["src/main.ts"], keys="")
    session.wait_for("three")
    session.type(" gpp")
    session.wait_for("This repository has no server yet.")
    session.type(" gFp")
    session.wait_for("main has no branch on a server that it could pull from.")
    git(project, "checkout", "-q", "--detach")
    session.type(" gpp")
    session.wait_for("You are on no branch.")
    quit(session)


def test_an_unsaved_file_stops_a_pull(iv, folder):
    project = make_server(folder)
    session = open_status(iv, folder, project, ["src/main.ts"], keys="")
    session.wait_for("three")
    session.type("x gFp")
    session.wait_for("main.ts isn't saved.")
    quit(session)


def test_stops_a_push_that_hangs(iv, folder):
    project = make_server(folder)
    commit(project, "a.txt", "a\n", "Mine")
    hook = refuse_pushes(project / ".git", "pre-push", "never")
    hook.write_bytes(b"#!/bin/sh\nsleep 60\n")
    session = open_status(iv, folder, project)
    wait_for_page(session, "1 to push")
    session.type("pp")
    wait_for_page(session, "harbor  main", "Pushing ...")
    # Everything else goes on meanwhile. If Git was slow, because the computer has much to do, iv looks again only after 15 seconds.
    write(project, "b.txt", "b\n")
    session.wait_for("b.txt", seconds=25)
    session.type("/b.txt\rs")
    session.wait_for("Staged b.txt.")
    session.type("p")
    session.wait_for("stop it")
    session.type("x")
    session.wait_for("Stopped.")
    assert titles(folder / "server.git") == ["Begin"]
    quit(session)
