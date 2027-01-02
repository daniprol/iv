"""Rebasing in a real repository: another order, commits that go into others, other messages, and conflicts in between."""

import os

from git_signs import git
from git_status import make_repository, open_status, quit, state_of, wait_for_page, write


def commit(project, title, files):
    for name, text in files.items():
        write(project, name, text)
    git(project, "add", ".")
    git(project, "commit", "-qm", title)


def titles(project, count=20):
    return git(project, "log", f"--max-count={count}", "--format=%s").split("\n")[:-1]


def make_branch(folder):
    """Five commits on a branch. The second and the fourth change the same line, so they can't change places without a conflict."""
    project = make_repository(folder)
    write(project, "hours.ts", "const hours = 0\n")
    git(project, "add", ".")
    git(project, "commit", "-q", "--amend", "--no-edit")
    git(project, "checkout", "-qb", "feat/auth")
    commit(project, "Add tokens", {"tokens.ts": "token\n"})
    commit(project, "Limit hours", {"hours.ts": "const hours = 1\n"})
    commit(project, "Check tokns", {"check.ts": "check\n"})
    commit(project, "More hours", {"hours.ts": "const hours = 8\n"})
    commit(project, "Oops, tokens", {"tokens.ts": "tokens\n"})
    return project


def steps_on(session):
    """The steps on the page, as `pick Add tokens`."""
    steps = []
    for line in session.screen.lines():
        words = line[3:].replace("╰", " ").split()
        if words and words[0] in ("pick", "reword", "edit", "squash", "fixup", "drop") and line.startswith((" ▶ ", " ▼ ")):
            steps.append(f"{words[0]} {' '.join(words[2:]).split(' Ada,')[0]}")
    return steps


def test_reorders_joins_and_renames_five_commits_with_a_conflict(iv, folder):
    """Only with what the screen says."""
    project = make_branch(folder)
    before = state_of(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "Oops, tokens", "? all keys")
    session.type("r")
    session.wait_for("change the commits of this branch")
    session.type("i")
    wait_for_page(session, "Rebase  feat/auth  5 commits", "goes onto", "Begin", "Enter start", "Ctrl-J down")
    assert steps_on(session) == ["pick Add tokens", "pick Limit hours", "pick Check tokns", "pick More hours", "pick Oops, tokens"], session.picture()
    # The last one goes below the first one, and into it.
    session.type("G\x0b\x0b\x0bf")
    wait_for_page(session, "and then 4")
    # "More hours" goes above "Limit hours", and "Check tokens" gets a better name.
    session.type("/More\r\x0b\x0b/tokns\rr")
    session.wait_until(lambda _: steps_on(session) == ["pick Add tokens", "fixup Oops, tokens", "pick More hours", "pick Limit hours", "reword Check tokns"], "the steps")
    assert state_of(project) == before, "Something has happened before Enter."
    session.type("\r")
    session.wait_for("Conflict 1 of 1")
    session.wait_for("feat/auth: More hours")
    session.type(" g2 gs")
    session.wait_for("All conflicts are solved")
    session.type(" gC")
    session.wait_for("feat/auth: Limit hours")
    session.type(" g1 gs")
    session.wait_for("All conflicts are solved")
    session.type(" gC")
    session.wait_for(":wq goes on, :q stops here")
    session.wait_for("Check tokns")
    session.type("cwCheck\x1bwcwtokens\x1b:wq\r")
    session.wait_for("The rebase is done.")
    assert titles(project) == ["Check tokens", "More hours", "Add tokens", "Begin"]
    assert git(project, "show", "HEAD:hours.ts") == "const hours = 8\n"
    assert git(project, "show", "HEAD~2:tokens.ts") == "tokens\n"
    assert git(project, "status", "--porcelain", "--branch") == "## feat/auth\n"
    # All of it is one step back.
    session.type(" gU")
    session.wait_for("The branch is as it was before the rebase.")
    assert state_of(project) == before
    quit(session)


def test_solves_a_conflict_before_git_has_ended(iv, folder):
    """Git writes the conflict into the file, and works on for a while. On Windows, that can be seconds."""
    project = make_branch(folder)
    # Only what iv saves for `:gitundo` has an index of its own.
    git(project, "config", "filter.slow.clean", "if [ \"$GIT_INDEX_FILE\" ]; then sleep 2; fi; cat")
    (project / ".git/info").mkdir(exist_ok=True)
    (project / ".git/info/attributes").write_text("hours.ts filter=slow\n")
    session = open_status(iv, folder, project, keys=":gitrebase\r")
    wait_for_page(session, "Limit hours", "More hours")
    session.type("/More\r\x0b\x0b\r")
    session.wait_for("feat/auth: More hours")
    session.type(" g2 gs")
    session.wait_for("All conflicts are solved")
    session.type(" gC")
    # The file is open already, so iv shows the next conflict at once.
    session.wait_for("feat/auth: Limit hours")
    session.type(" g1 gs")
    session.wait_for("All conflicts are solved")
    session.type(" gC")
    session.wait_for("Git still works on the last step. After it, iv goes on.")
    session.wait_for("The rebase is done.")
    assert git(project, "show", "HEAD:hours.ts") == "const hours = 8\n"
    quit(session)


def test_joins_messages_and_stops_to_change_a_commit(iv, folder):
    project = make_branch(folder)
    write(project, "src/main.ts", "not committed\n")
    session = open_status(iv, folder, project, keys=":gitrebase\r")
    wait_for_page(session, "What you haven't committed waits", "pick")
    session.type("jjs")
    session.wait_for("squash")
    session.type("kk")
    session.type("e\r")
    session.wait_for("Stopped at")
    wait_for_page(session, "Add tokens. Change files and stage them")
    assert (project / "src/main.ts").read_bytes() == b"one\ntwo\nthree\n"
    write(project, "more.ts", "more\n")
    git(project, "add", ".")
    session.type(" gg")
    wait_for_page(session, "Rebase of feat/auth onto main  step 1 of 5", "now    edit", "next   pick", "C go on")
    session.type("C")
    session.wait_for(":wq goes on, :q stops here")
    wait_for_page(session, "Limit hours", "Check tokns")
    # Somebody has to think about it first.
    session.type(":q\r")
    session.wait_for("The rebase waits.")
    session.type("C")
    session.wait_for(":wq goes on, :q stops here")
    session.type("ggdGiHours and tokens\x1b:wq\r")
    session.wait_for("The rebase is done.")
    assert titles(project) == ["Oops, tokens", "More hours", "Hours and tokens", "Add tokens", "Begin"]
    assert git(project, "show", "--name-only", "--format=", "HEAD~3") == "more.ts\ntokens.ts\n"
    assert (project / "src/main.ts").read_bytes() == b"not committed\n"
    quit(session)


def test_one_key_for_one_commit(iv, folder):
    """In the history: another message, leaving one out, and taking one over from another branch."""
    project = make_branch(folder)
    session = open_status(iv, folder, project, keys=":gitlog!\r")
    wait_for_page(session, "feat/auth  Oops, tokens", "main  Begin", "l all branches")
    session.type("/tokns\rrr")
    session.wait_for(":wq goes on, :q stops here")
    session.type("ccCheck tokens\x1b:wq\r")
    session.wait_for("The rebase is done.")
    wait_for_page(session, "Check tokens", "Oops, tokens")
    session.type("/Oops\rrd")
    session.wait_until(lambda screen: "Oops" not in screen.text() and "The rebase is done." in screen.text(), "the history without it")
    assert titles(project) == ["More hours", "Check tokens", "Limit hours", "Add tokens", "Begin"]
    session.type("U")
    session.wait_for("The branch is as it was before the rebase.")
    session.wait_for("Oops")
    git(project, "checkout", "-q", "main")
    session.type("gr")
    session.wait_for("main  Begin")
    session.type("l")
    session.wait_for("feat/auth  Oops")
    session.type("/Add tokens\rcp")
    session.wait_for("is in your branch too now")
    assert titles(project) == ["Add tokens", "Begin"]
    session.type("l")
    session.wait_until(lambda screen: "Oops" not in screen.text() and "main  Add tokens" in screen.text(), "only this branch")
    session.type("/Add tokens\rcv")
    session.wait_for("A new commit takes")
    assert titles(project) == ['Revert "Add tokens"', "Add tokens", "Begin"]
    # Enter shows a commit, and q goes back to the same line.
    session.wait_for("main  Revert")
    session.type("\r")
    session.wait_for("q goes back to the list")
    session.wait_for("┃ token")
    session.type("q")
    session.wait_for("main  Revert")
    session.type("y")
    session.wait_for(f"Copied {git(project, 'rev-parse', '--short', 'HEAD~1').strip()}.")
    quit(session)


def test_puts_a_branch_on_top_of_another_one(iv, folder):
    project = make_branch(folder)
    git(project, "checkout", "-q", "main")
    commit(project, "Work of others", {"others.ts": "others\n"})
    git(project, "checkout", "-q", "feat/auth")
    session = open_status(iv, folder, project, keys=" gr")
    session.wait_for("put your branch on top of another one")
    session.type("o")
    session.wait_for("Put this branch on top of")
    session.wait_for("Work of others")
    session.type("main\r")
    session.wait_for("This branch is on top of main now.")
    assert titles(project, 6)[-1] == "Work of others"
    # Only the steps of this branch, without those of others.
    session.type(":gitrebase\r")
    wait_for_page(session, "Rebase  feat/auth  5 commits", "Work of others")
    session.type("q:gitrebase onto nowhere\r")
    session.wait_for("Git says: fatal: invalid upstream 'nowhere'")
    session.type(":gitrebase from nowhere\r")
    session.wait_for("Git knows no commit nowhere")
    quit(session)


def test_says_what_somebody_should_know_first(iv, folder):
    """Commits that are pushed, merges, and repairs that are put in their place."""
    project = make_branch(folder)
    server = folder / "server.git"
    git(folder, "init", "-q", "--bare", str(server))
    git(project, "remote", "add", "origin", str(server))
    git(project, "push", "-q", "origin", "main", "feat/auth")
    write(project, "check.ts", "checked\n")
    git(project, "commit", "-qam", "fixup! Check tokns")
    git(project, "branch", "side", "HEAD~1")
    git(project, "checkout", "-q", "side")
    commit(project, "On the side", {"side.ts": "side\n"})
    git(project, "checkout", "-q", "feat/auth")
    git(project, "merge", "-q", "--no-edit", "side")
    session = open_status(iv, folder, project, keys=":gitrebase\r")
    wait_for_page(session, "5 of these commits are pushed already.", "There is a merge in between.", "1 repair stands below the commit that it repairs.")
    assert steps_on(session)[2:4] == ["pick Check tokns", "fixup fixup! Check tokns"], session.picture()
    # Dropping one alone asks first, because of the same things.
    session.type(f"q:gitrebase drop {git(project, 'rev-parse', ':/Add tokens').strip()}\r")
    session.wait_until(lambda _: steps_on(session)[:1] == ["drop Add tokens"], "the steps")
    wait_for_page(session, "pushed already", "Enter start")
    session.type("u")
    session.wait_for("This is how it began.")
    session.type("q")
    assert titles(project, 1) == ["Merge branch 'side' into feat/auth"]
    quit(session)


def test_a_hook_that_refuses_a_message(iv, folder):
    project = make_branch(folder)
    hook = project / ".git" / "hooks" / "commit-msg"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text('#!/bin/sh\ngrep -q TICKET "$1" || { echo "No ticket number." >&2; exit 1; }\n')
    os.chmod(hook, 0o755)
    session = open_status(iv, folder, project, keys=":gitrebase reword HEAD\r")
    session.wait_for(":wq goes on, :q stops here")
    session.type("ccBetter\x1b:wq\r")
    session.wait_for("No ticket number.")
    session.type(" gC")
    session.wait_for(":wq goes on, :q stops here")
    session.wait_for("Better")
    session.type("A TICKET-1\x1b:wq\r")
    session.wait_for("The rebase is done.")
    assert titles(project, 2) == ["Better TICKET-1", "More hours"]
    quit(session)


def test_goes_on_with_a_rebase_from_a_terminal(iv, folder):
    """Somebody has started it elsewhere. iv shows where it is, changes the steps that are left, leaves one out, and stops it."""
    project = make_branch(folder)
    before = state_of(project)
    steps = folder / "steps.sh"
    steps.write_text('#!/bin/sh\nsed -i.old "1s/pick/edit/; 3s/pick/reword/" "$1"\n')
    os.chmod(steps, 0o755)
    git(project, "-c", f"sequence.editor={steps.as_posix()}", "rebase", "-q", "-i", "main")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Rebase of feat/auth onto main  step 1 of 5", "reword", "C go on")
    session.type("ri")
    wait_for_page(session, "Steps that are left  feat/auth  4 commits", "Enter keep these steps")
    assert steps_on(session) == ["pick Limit hours", "reword Check tokns", "pick More hours", "pick Oops, tokens"], session.picture()
    session.type("d\r")
    session.wait_for("These are the steps now.")
    session.type("C")
    session.wait_for(":wq goes on, :q stops here")
    session.type(":wq\r")
    # Without "Limit hours", the other commit about hours doesn't fit any more.
    session.wait_for("Conflict 1 of 1")
    session.type(":gitrebase skip\r")
    session.wait_for("The rebase is done.")
    assert titles(project) == ["Oops, tokens", "Check tokns", "Add tokens", "Begin"]
    git(project, "reset", "-q", "--hard", "ORIG_HEAD")
    assert state_of(project)[0] == before[0]
    quit(session)


def test_branches_in_between_move_along(iv, folder):
    """Only if somebody has told Git so, as with `git rebase`."""
    version = [int(part) for part in git(folder, "--version").split()[2].split(".")[:2]]
    if version < [2, 38]:
        return
    project = make_branch(folder)
    git(project, "branch", "first-part", "HEAD~2")
    git(project, "config", "rebase.updateRefs", "true")
    session = open_status(iv, folder, project, keys=":gitrebase\r")
    wait_for_page(session, "5 commits")
    session.type("G\x0b\x0bf\r")
    session.wait_for("The rebase is done.")
    assert titles(project) == ["More hours", "Check tokns", "Limit hours", "Add tokens", "Begin"]
    assert git(project, "log", "--format=%s", "first-part").split("\n")[0] == "Check tokns"
    assert git(project, "merge-base", "first-part", "HEAD") == git(project, "rev-parse", "first-part")
    quit(session)
