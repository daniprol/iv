"""Types commands that people use every day without thinking, and looks at what is on the disk afterwards."""

import subprocess
import time

from session import Session


def open_file(iv, folder, text="one\ntwo\n"):
    (folder / "a.txt").write_text(text)
    session = Session(iv, [str(folder / "a.txt")], folder)
    session.wait_for(text.split("\n")[0])
    return session


def test_goes_on_with_the_new_file_after_saveas(iv, folder):
    (folder / "b.txt").write_text("mine\n")
    session = open_file(iv, folder)
    session.type("x:saveas b.txt\r")
    session.wait_for("b.txt exists already")
    session.type(":saveas c.txt\r")
    session.wait_for("Saved c.txt")
    session.type("x:w\r:saveas ++p new/d.txt\r")
    session.wait_for("Saved new/d.txt")
    session.type("x:wqa\r")
    assert session.exit_code() == 0
    texts = [(folder / name).read_text() for name in ["a.txt", "b.txt", "c.txt", "new/d.txt"]]
    assert texts == ["one\ntwo\n", "mine\n", "e\ntwo\n", "\ntwo\n"]


def test_cq_keeps_git_from_making_a_commit(iv, folder):
    def git(*arguments):
        return subprocess.run(["git", *arguments], cwd=folder, capture_output=True, text=True).stdout

    git("init", "-q")
    git("config", "user.email", "ada@example.com")
    git("config", "user.name", "Ada")
    git("config", "core.editor", iv)
    (folder / "git-commit.sh").write_text("git commit --allow-empty\n")
    session = Session("/bin/sh", [str(folder / "git-commit.sh")], folder)
    session.wait_for("Please enter the commit message")
    session.type("ihello\x1b:w\r")
    session.wait_for("Saved")
    session.type(":cq\r")
    assert session.exit_code() != 0
    assert git("log", "--oneline") == ""


def test_says_which_folder_is_missing(iv, folder):
    session = open_file(iv, folder)
    session.type(":cd nowhere\r")
    session.wait_for("There is no folder")
    session.type(":w nowhere/a.txt\r")
    session.wait_for(":w ++p makes it")
    (folder / "src").mkdir()
    session.type(":cd src\r")
    session.wait_for("/src")
    session.type(":w b.txt\r")
    session.wait_for("Saved b.txt")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "src" / "b.txt").exists() and not (folder / "nowhere").exists()


def test_goes_back_in_time(iv, folder):
    session = open_file(iv, folder)
    session.type("dd")
    time.sleep(2.2)
    session.type("ithree \x1b:earlier 1s\r")
    session.wait_for("after change 1 of 2")
    session.type(":w\r")
    session.wait_for("Saved")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "two\n"


def test_runs_a_line_of_lua(iv, folder):
    session = open_file(iv, folder)
    session.type(":lua =2^10\r")
    session.wait_for("1024")
    session.type(":qa\r")
    assert session.exit_code() == 0


def test_stops_a_long_command(iv, folder):
    session = open_file(iv, folder, "line\n" * 300_000)
    session.type(":g/line/norm Ax\r")
    time.sleep(0.3)
    session.type("\x03")
    session.wait_for("Stopped.")
    session.type("u:g/line/d\r")
    session.type(":w\r")
    session.wait_for("Saved")
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == ""
