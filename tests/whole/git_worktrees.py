"""The page with the worktrees: what waits in each of them, going there and back, and making and removing them."""

from git_notes import AGENT, LEAVE
from git_signs import git
from git_status import make_repository, open_status, quit, state_of, wait_for_page, write


def add_worktrees(project):
    """Two agents: one has changed files, and the other one has committed everything."""
    git(project, "worktree", "add", "-q", "-b", "feat/refunds", "../harbor-refunds")
    git(project, "worktree", "add", "-q", "-b", "fix/login", "../harbor-login")
    refunds, login = project.parent / "harbor-refunds", project.parent / "harbor-login"
    write(refunds, "src/main.ts", "one\ntwo\nrefunds\n")
    write(refunds, "src/refunds.ts", "new\n")
    write(login, "src/main.ts", "login\ntwo\nthree\n")
    git(login, "commit", "-qam", "Repair the login")
    return refunds, login


def open_worktrees(iv, folder, project, arguments=(), columns=120):
    # Git says where a worktree really is. On a Mac, the folder of a test is behind a link, and then it would be outside the home folder.
    return open_status(iv, folder.resolve(), project, arguments, keys=" gw", columns=columns)


def line_with(session, *texts):
    return any(all(text in line for text in texts) for line in session.screen.lines())


def wait_for_line(session, *texts):
    session.wait_until(lambda screen: line_with(session, *texts), f"a line with {texts}")


def wait_without(session, text):
    session.wait_until(lambda screen: text not in screen.text(), f"a screen without {text}")


def test_looks_at_two_agents_without_closing_iv(iv, folder):
    """The whole way: see what waits, review one, go on to the other one, work there, and come back."""
    project = make_repository(folder)
    refunds, login = add_worktrees(project)
    session = open_worktrees(iv, folder, project, ["src/main.ts"])
    wait_for_page(session, "harbor  3 worktrees", "Enter open", "d review", "n new", "x remove")
    wait_for_line(session, "main  harbor  you are here", "nothing to review")
    wait_for_line(session, "feat/refunds  ../harbor-refunds", "2 files to review")
    wait_for_line(session, "fix/login  ../harbor-login", "1 commit to review")
    # The files and commits are there too, without going anywhere.
    session.type("/refunds\r\t")
    wait_for_line(session, "src/refunds.ts", "+")
    # One review can be edited and staged. What is staged doesn't wait any more.
    session.type("d")
    wait_for_page(session, "in harbor-refunds", "- three", "refunds")
    session.type("/refunds\r gs")
    session.wait_for("new")
    session.wait_until(lambda screen: git(refunds, "diff", "--cached", "--name-only") == "src/main.ts\n", "a staged file")
    session.type(" gw")
    wait_for_line(session, "feat/refunds", "1 file to review")
    # The other one has only commits.
    session.type("/login\rd")
    wait_for_page(session, "Since main in harbor-login", "login", "one")
    session.type(" gw")
    wait_for_line(session, "fix/login", "1 commit to review")
    # Now somebody works there. The same file is open, but the one of this worktree.
    session.type("/fix.login\r\r")
    session.wait_for("You are in harbor-login now, on fix/login.")
    session.type("ggAs work\x1b:w\r")
    session.wait_until(lambda screen: (login / "src/main.ts").read_text() == "logins work\ntwo\nthree\n", "a saved file")
    assert (project / "src/main.ts").read_text() == "one\ntwo\nthree\n"
    session.type(" gd")
    wait_for_page(session, "Review", "logins work")
    session.type(" gw")
    wait_for_line(session, "fix/login  ../harbor-login  you are here", "1 file, 1 commit to review")
    session.type("gg\r")
    session.wait_for("You are in harbor now, on main.")
    session.type(":pwd\r")
    session.wait_for(project.resolve().as_posix())
    quit(session)


def test_makes_and_removes_worktrees(iv, folder):
    project = make_repository(folder)
    session = open_worktrees(iv, folder, project)
    wait_for_page(session, "harbor  1 worktree", "n makes one")
    session.type("n")
    wait_for_page(session, ":gitworktree", "The name of a branch")
    session.type("feat/refunds\r")
    session.wait_for("with the new branch feat/refunds")
    wait_for_line(session, "feat/refunds  ../harbor-feat-refunds", "nothing to review")
    made = folder / "harbor-feat-refunds"
    assert (made / "src/main.ts").read_text() == "one\ntwo\nthree\n"
    # The cursor is on it already. Something that isn't committed protects it.
    write(made, "new.ts", "new\n")
    session.wait_for("1 file to review")
    session.type("x")
    session.wait_for("harbor-feat-refunds has 1 file that isn't committed. d reviews it.")
    (made / "new.ts").unlink()
    wait_without(session, "1 file to review")
    session.type("x")
    wait_for_page(session, "Remove harbor-feat-refunds", "keep the branch")
    assert made.exists()
    session.type("x")
    session.wait_for("Removed harbor-feat-refunds.")
    session.wait_for("harbor  1 worktree")
    assert not made.exists() and "feat/refunds" in git(project, "branch")
    # The branch is there now, and goes with the next one.
    session.type(":gitworktree feat/refunds\r")
    session.wait_for("with the branch feat/refunds")
    wait_for_line(session, "feat/refunds", "nothing to review")
    session.type("x")
    session.wait_for("main has all of its commits")
    session.type("b")
    session.wait_for("Removed harbor-feat-refunds and the branch feat/refunds.")
    assert not made.exists() and "feat/refunds" not in git(project, "branch")
    quit(session)


def test_a_branch_with_new_commits_stays(iv, folder):
    project = make_repository(folder)
    add_worktrees(project)
    session = open_worktrees(iv, folder, project)
    wait_for_line(session, "fix/login", "1 commit to review")
    session.type("/login\rx")
    wait_for_page(session, "Remove harbor-login", "keep the branch")
    assert "delete the branch" not in session.screen.text(), session.picture()
    session.type("\x1b")
    wait_without(session, "delete the folder")
    session.type("ggx")
    session.wait_for("harbor has the repository, and all others need it.")
    session.type(":gitworktree fix/login\r")
    session.wait_for("fix/login is in ~/harbor-login already.")
    session.type(":gitworktree bad..name\r")
    session.wait_for("'bad..name' is not a valid branch name")
    quit(session)


def test_says_what_is_special(iv, folder):
    """Without a branch, locked by an agent, or deleted without telling Git."""
    project = make_repository(folder)
    for name in ["a", "b"]:
        git(project, "worktree", "add", "-q", "--detach", f"../harbor-{name}")
    git(project, "worktree", "lock", "--reason", "an agent works here", "../harbor-a")
    (folder / "harbor-b").rename(folder / "elsewhere")
    session = open_worktrees(iv, folder, project)
    wait_for_line(session, "no branch  ../harbor-a", "nothing to review")
    wait_for_line(session, "no branch  ../harbor-b", "its folder is gone")
    session.type("/harbor-a\r")
    session.wait_for("locked: an agent works here")
    session.type("x")
    session.wait_for("harbor-a is locked: an agent works here")
    session.type("/harbor-b\r\r")
    session.wait_for("The folder is gone.")
    session.type("x")
    session.wait_for("take it out of this list")
    session.type("x")
    session.wait_for("harbor  2 worktrees")
    quit(session)


def test_a_file_of_another_worktree_has_its_own_review(iv, folder):
    """Without going there: whoever has such a file open means its worktree."""
    project = make_repository(folder)
    refunds, _ = add_worktrees(project)
    session = open_status(iv, folder, project, [str(refunds / "src/main.ts")], keys=" gd")
    wait_for_page(session, "in harbor-refunds", "- three", "src/refunds.ts")
    session.type(":e ~/harbor/src/main.ts\r")
    session.wait_for("three")
    session.type(" gd")
    session.wait_for("There is nothing to review.")
    quit(session)


def test_throws_away_and_undoes_in_a_worktree(iv, folder):
    """`.git` is a file there, and not a folder."""
    project = make_repository(folder)
    refunds, _ = add_worktrees(project)
    before = state_of(refunds)
    session = open_status(iv, folder, project, keys=" gw")
    wait_for_line(session, "feat/refunds", "2 files to review")
    session.type("/refunds\r gg")
    wait_for_page(session, "harbor-refunds  feat/refunds", "Not staged  2 files")
    session.type("x")
    session.wait_for("The changes in main.ts are gone.")
    assert (refunds / "src/main.ts").read_text() == "one\ntwo\nthree\n"
    session.wait_for("Not staged  1 file")
    session.type("U")
    session.wait_for("src/main.ts is as it was before.")
    assert state_of(refunds) == before
    quit(session)


def test_goes_there_from_the_status_page(iv, folder):
    project = make_repository(folder)
    add_worktrees(project)
    session = open_status(iv, folder, project, ["src/main.ts"], columns=120)
    session.wait_for("Worktrees  3")
    session.type("w")
    wait_for_line(session, "fix/login", "1 commit to review")
    # It goes back to the page where it was opened, and after that to the text.
    session.type("w")
    session.wait_for("Worktrees  3")
    session.type("q")
    session.wait_for("three")
    session.type(" gg")
    session.wait_for("Worktrees  3")
    session.type("/Worktrees\r\t/harbor-login\r\r")
    session.wait_for("You are in harbor-login now, on fix/login.")
    wait_for_page(session, "login", "three")
    # Beside the code, the page is about the worktree where iv works, and the keys stay with the text.
    session.type(" ge")
    wait_for_page(session, " Files   Git ", "fix/login")
    session.type("\x17l gw")
    wait_for_line(session, "main  harbor")
    session.type("gg\r")
    session.wait_for("You are in harbor now, on main.")
    session.wait_until(lambda screen: "fix/login" not in screen.text(), "the status of harbor")
    session.type("x")
    session.wait_until(lambda screen: "ne" in screen.text() and "one" not in screen.text(), "a letter less in the text")
    quit(session)


def start_agent(session, folder, name):
    """In the worktree of the line at the cursor."""
    session.type("T")
    session.wait_for("TERMINAL")
    session.type(f"exec python3 '{folder / 'agent.py'}' '{folder / name}'\r")
    session.wait_for("agent is ready")
    session.type(LEAVE + " gw")
    session.wait_for("3 worktrees")


def test_each_agent_gets_the_notes_about_its_files(iv, folder):
    project = make_repository(folder)
    add_worktrees(project)
    (folder / "agent.py").write_text(AGENT)
    session = open_worktrees(iv, folder, project)
    session.wait_for("3 worktrees")
    for name in ["refunds", "login"]:
        session.type(f"/harbor-{name}\r")
        start_agent(session, folder, name)
    wait_for_line(session, "feat/refunds", "Claude Code")
    wait_for_line(session, "fix/login", "Claude Code")
    session.type("x")
    session.wait_for("Claude Code still runs there.")
    for name, text in [("refunds", "Why refunds?"), ("login", "Why login?")]:
        session.type(f":e ~/harbor-{name}/src/main.ts\r")
        session.wait_for("two")
        session.type(f":1gitnote {text}\r")
        session.wait_for(f"┃ {text}")
    session.type(" ga")
    session.wait_for("1 note typed here. Enter sends it. 1 note is for another agent")
    session.type("\r")
    session.wait_until(lambda screen: (folder / "login").exists(), "notes for the first agent")
    session.type(LEAVE + ":gitnotes send\r")
    session.wait_for("1 note typed here. Enter sends it.")
    session.type("\r")
    session.wait_until(lambda screen: (folder / "refunds").exists(), "notes for the second agent")
    assert b"\rsrc/main.ts:1\r> login\rWhy login?" in (folder / "login").read_bytes().replace(b"\n", b"\r")
    assert b"\rsrc/main.ts:1\r> one\rWhy refunds?" in (folder / "refunds").read_bytes().replace(b"\n", b"\r")
    session.type(LEAVE)
    quit(session)
