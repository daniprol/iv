"""Commits in a real repository, without leaving iv."""

from git_signs import git, open_committed, quit_without_saving, wait_for_signs

TEXT = "one\ntwo\nthree\nfour\n"


def open_with_hook(iv, folder):
    """A hook that says no as long as there is no file with the name `ok`."""
    session, file = open_committed(iv, folder, TEXT)
    git(folder, "config", "user.name", "Ada")
    git(folder, "config", "user.email", "ada@example.com")
    hook = folder / ".git" / "hooks" / "pre-commit"
    hook.parent.mkdir(exist_ok=True)
    hook.write_bytes(b'#!/bin/sh\n[ -e ok ] || { echo "lint says no" >&2; exit 1; }\n')
    hook.chmod(0o755)
    return session, file


def test_commits_two_of_four_lines_although_a_hook_says_no_first(iv, folder):
    session, _ = open_with_hook(iv, folder)
    session.type(" gcc")
    session.wait_for("Nothing is staged")
    session.type(":%s/^/new /\r")
    wait_for_signs(session, "┇┇┇┇")
    session.type("ggjVj gs")
    wait_for_signs(session, "┇  ┇")
    session.type(" gcc")
    session.wait_for("# Please enter the commit message")
    session.type("iBetter middle\x1b:wq\r")
    session.wait_for("There is no commit. lint says no")
    assert git(folder, "log", "--format=%s") == "Add the file\n"

    (folder / "ok").write_bytes(b"")
    session.type(" gcc")
    session.wait_for("Better middle")
    session.type(":wq\r")
    session.wait_for("] Better middle")
    assert git(folder, "log", "--format=%s") == "Better middle\nAdd the file\n"
    assert git(folder, "show", "HEAD:inner/a file.txt") == "one\nnew two\nnew three\nfour\n"
    wait_for_signs(session, "┇  ┇")
    quit_without_saving(session)


def test_changes_the_message_of_the_last_commit(iv, folder):
    session, _ = open_with_hook(iv, folder)
    (folder / "ok").write_bytes(b"")
    session.type(" gca")
    session.wait_for("It has some lines.")
    session.type(":q\r")
    session.wait_for("There is no commit")
    assert git(folder, "log", "--format=%s") == "Add the file\n"
    session.type(" gca")
    session.wait_for("It has some lines.")
    session.type("ccAnother title\x1b:wq\r")
    session.wait_for("] Another title")
    assert git(folder, "log", "--format=%s") == "Another title\n"
    quit_without_saving(session)


def test_iv_ends_when_git_is_done(iv, folder):
    session, _ = open_with_hook(iv, folder)
    session.type("x gs")
    session.wait_for("Staged 1 change.")
    session.type(":w\r gcc")
    session.wait_for("# Please enter the commit message")
    session.type("iLast\x1b:wqa\r")
    session.wait_for("There is no commit. lint says no")
    (folder / "ok").write_bytes(b"")
    session.type(" gcc")
    session.wait_for("# Please enter the commit message")
    session.type(":only\r:wq\r")
    assert session.exit_code() == 0
    assert git(folder, "log", "--format=%s") == "Last\nAdd the file\n"


def test_takes_a_file_out_of_the_next_commit(iv, folder):
    session, _ = open_committed(iv, folder, TEXT)
    session.type("x gs")
    session.wait_for("Staged 1 change.")
    assert git(folder, "diff", "--cached", "--name-only") == "inner/a file.txt\n"
    session.type(" gu")
    session.wait_for("Nothing of this file is staged now.")
    assert git(folder, "diff", "--cached", "--name-only") == ""
    wait_for_signs(session, "┇   ")
    quit_without_saving(session)


def test_selected_lines_can_be_typed(iv, folder):
    session, _ = open_committed(iv, folder, TEXT)
    session.type(":%s/^/new /\r")
    wait_for_signs(session, "┇┇┇┇")
    session.type(":2,3gitrestore\r")
    wait_for_signs(session, "┇  ┇")
    session.type(":3gitstage\r")
    session.wait_for("There are no changes in this line.")
    session.type("GV:gitstage\r")
    wait_for_signs(session, "┇   ")
    quit_without_saving(session)
