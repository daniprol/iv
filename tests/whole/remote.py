"""`iv ssh://computer/file`: the editor is here, and the files are on another computer."""

import hashlib
import os
import platform
import shutil
import tarfile
import time
from pathlib import Path

import ctl
from git_signs import git
from other_computer import OtherComputer
from session import Session


def computer_with_project(folder, program, is_real=False):
    """It has a project in `~/app`."""
    computer = OtherComputer(folder, program, is_real)
    (computer.home / "app/src").mkdir(parents=True)
    (computer.home / "app/.git").mkdir()
    (computer.home / "app/src/main.py").write_text("import os\n\ndef start():\n    print('hello')\n")
    (computer.home / "app/notes.txt").write_text("remember the milk\n")
    return computer


def open_there(iv, computer, *paths, **options):
    return Session(iv, [f"ssh://web/{path}" for path in paths], computer.here, variables=computer.variables, **options)


def wait_until(condition, seconds=10):
    end = time.perf_counter() + seconds
    while not condition():
        assert time.perf_counter() < end, "It did not happen."
        time.sleep(0.02)


def quit_without_saving(session):
    session.type("\x1b:qa!\r")
    assert session.exit_code() == 0


def works_on_a_project(iv, computer):
    """Opens a file, changes it, goes to another one with the picker, and finds text."""
    main = computer.home / "app/src/main.py"
    session = open_there(iv, computer, "~/app/src/main.py", rows=30, columns=120)
    session.wait_for("def start")
    session.wait_for("web:src/main.py")
    session.type("ccimport sys\x1b:w\r")
    session.wait_for("Saved src/main.py")
    assert main.read_text().startswith("import sys\n")
    session.type("\x10notes")
    session.wait_for("remember the milk")
    session.type("\r")
    session.wait_for("web:notes.txt")
    session.type(":pick text\rprint(")
    session.wait_for("src/main.py:4:")
    session.type("\r")
    session.wait_for("4:5")
    session.type("dd:wq\r")
    assert session.exit_code() == 0
    assert main.read_text() == "import sys\n\ndef start():\n"


def test_works_on_a_project(iv, folder):
    works_on_a_project(iv, computer_with_project(folder, iv))


def test_works_with_the_real_ssh(iv, folder):
    """Needs the server of OpenSSH. The other tests only need a shell."""
    if not shutil.which("sshd", path="/usr/sbin:/usr/local/sbin") or not shutil.which("ssh"):
        print("This computer has no sshd, so this wasn't tested.")
        return
    if os.getuid() == 0:
        # sshd wants it, and its package makes it only when the service starts.
        Path("/run/sshd").mkdir(exist_ok=True)
    computer = computer_with_project(folder, iv, is_real=True)
    works_on_a_project(iv, computer)
    # A line on which nothing arrives any more looks like a quiet one. ssh asks every five seconds.
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("remember the milk")
    computer.freeze()
    session.wait_for("No connection to web", seconds=25)
    quit_without_saving(session)


def test_opens_folders_and_the_home_folder(iv, folder):
    computer = computer_with_project(folder, iv)
    session = open_there(iv, computer, "~/app")
    session.wait_for("notes.txt")
    quit_without_saving(session)
    session = Session(iv, ["ssh://web"], computer.here, variables=computer.variables)
    session.wait_for("NORMAL")
    session.type(":e ~/app/notes.txt\r")
    session.wait_for("remember the milk")
    quit_without_saving(session)


def test_typing_does_not_wait_for_a_slow_line(iv, folder):
    """Every key has to cross half the world, twice, but nobody waits for it."""
    computer = computer_with_project(folder, iv)
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("remember the milk")
    computer.delay(0.5)
    session.type("i")
    session.wait_for("INSERT")
    slowest = 0
    for count in range(1, 30):
        start = time.perf_counter()
        session.type("x")
        session.wait_for("x" * count + "remember")
        slowest = max(slowest, session.drawn - start)
    # It is about a hundredth of a second. Machines for tests are sometimes busy.
    assert slowest < 0.25, f"One key took {slowest:.3f} seconds."
    session.type("\x1b:w\r")
    session.wait_for("Saved notes.txt")
    # What was saved right before the end arrives too.
    session.type("Ilast \x1b:wq\r")
    assert session.exit_code() == 0
    assert (computer.home / "app/notes.txt").read_text().startswith("last xxx")


def test_goes_on_after_a_break(iv, folder):
    """The text stays, saving says that it doesn't work, and later it does."""
    computer = computer_with_project(folder, iv)
    notes = computer.home / "app/notes.txt"
    session = open_there(iv, computer, "~/app/notes.txt", columns=130)
    session.wait_for("remember the milk")
    computer.cut()
    session.wait_for("No connection to web")
    session.type("Ostill here\x1b")
    session.wait_for("still here")
    session.wait_for("[no connection]")
    session.type(":w\r")
    session.wait_for("there is no connection to web")
    assert notes.read_text() == "remember the milk\n"
    # A copy on this computer always works.
    session.type(":w here:~/copy.txt\r")
    wait_until((computer.here / "copy.txt").exists)
    assert (computer.here / "copy.txt").read_text() == "still here\nremember the milk\n"
    computer.repair()
    session.wait_for("connected to web again", seconds=15)
    session.type(":w\r")
    session.wait_for("Saved notes.txt")
    assert notes.read_text() == "still here\nremember the milk\n"
    session.type(":q\r")
    assert session.exit_code() == 0
    # Nobody could have answered a question of ssh by then.
    assert "BatchMode=yes" in computer.calls()[-1]


def test_gives_up_if_nobody_lets_it_in(iv, folder):
    """Some computers shut out who tries too often. The text can still go to a file here."""
    computer = computer_with_project(folder, iv)
    session = open_there(iv, computer, "~/app/notes.txt", columns=130)
    session.wait_for("remember the milk")
    computer.cut("ada@web: Permission denied (publickey).")
    session.wait_for(":w here:~/notes.txt", seconds=15)
    tries = len(computer.calls())
    time.sleep(3)
    assert len(computer.calls()) == tries
    session.type("Omine\x1b:w here:~/notes.txt\r")
    wait_until((computer.here / "notes.txt").exists)
    quit_without_saving(session)


def test_a_save_that_broke_off(iv, folder):
    """The file is written, but the connection breaks before iv hears of it. Afterwards iv looks, and knows."""
    computer = computer_with_project(folder, iv)
    session = open_there(iv, computer, "~/app/notes.txt", columns=130)
    session.wait_for("remember the milk")
    computer.delay(0.4)
    session.type("dd:w\r")
    wait_until(lambda: (computer.home / "app/notes.txt").read_text() != "remember the milk\n")
    computer.cut()
    session.wait_for("No connection to web")
    session.wait_for("[+]")
    computer.delay(0)
    computer.repair()
    session.wait_for("connected to web again", seconds=15)
    session.wait_until(lambda screen: "[+]" not in screen.text(), "a file without changes")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_somebody_else_changes_the_file_during_a_break(iv, folder):
    computer = computer_with_project(folder, iv)
    notes = computer.home / "app/notes.txt"
    session = open_there(iv, computer, "~/app/notes.txt", columns=130)
    session.wait_for("remember the milk")
    session.type("Omine\x1b")
    computer.cut()
    session.wait_for("No connection to web")
    notes.write_text("theirs\n")
    computer.repair()
    session.wait_for("connected to web again", seconds=15)
    session.type(":w\r")
    session.wait_for("changed")
    assert notes.read_text() == "theirs\n"
    quit_without_saving(session)


def test_a_crash_here_loses_nothing(iv, folder):
    """The recovery files are on this computer."""
    computer = computer_with_project(folder, iv)
    session = open_there(iv, computer, "~/app/notes.txt", columns=130)
    session.wait_for("remember the milk")
    session.type("Omine\x1b")
    recovery = computer.here / "state/iv/recovery"
    wait_until(lambda: [file for file in recovery.glob("*/*") if file.name != "lock"])
    time.sleep(1)
    session.crash()
    session = open_there(iv, computer, "~/app/notes.txt", columns=130)
    session.wait_for("wasn't saved when iv crashed")
    session.type(":recover\r")
    session.wait_for("mine")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert (computer.home / "app/notes.txt").read_text() == "mine\nremember the milk\n"
    assert not list((computer.home).glob(".local/state/iv/recovery/*/*"))


def test_opens_several_files_and_goes_to_a_line(iv, folder):
    computer = computer_with_project(folder, iv)
    session = Session(
        iv, ["+4", "ssh://ada@web:2222/~/app/src/main.py", "ssh://ada@web:2222/~/app/notes.txt"],
        computer.here, variables=computer.variables,
    )
    session.wait_for("4:1 ")
    session.wait_for("ada@web:2222:src/main.py")
    session.type("]b")
    session.wait_for("remember the milk")
    assert "-p 2222 -- ada@web sh -c" in computer.calls()[0]
    quit_without_saving(session)


def test_files_of_this_computer(iv, folder):
    """They have `here:` in front. Everything works as with the others."""
    computer = computer_with_project(folder, iv)
    (computer.here / "local.txt").write_text("on this computer\n")
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("remember the milk")
    session.type(":e here:~/lo\t")
    session.wait_for(":e here:~/local.txt")
    session.type("\r")
    session.wait_for("on this computer")
    session.type("dd:w\r")
    session.wait_for("Saved here:~/local.txt")
    session.wait_until(lambda screen: "[+]" not in screen.text(), "a file without changes")
    assert (computer.here / "local.txt").read_text() == ""
    session.type(":q\r")
    assert session.exit_code() == 0


def test_undo_goes_on_after_closing(iv, folder):
    """The steps are kept on this computer, and not on the other one."""
    computer = computer_with_project(folder, iv)
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("remember the milk")
    session.type("dd:wq\r")
    assert session.exit_code() == 0
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("web:notes.txt")
    session.type("u")
    session.wait_for("remember the milk")
    session.type(":q!\r")
    assert session.exit_code() == 0
    assert list((computer.here / "state/iv/undo").iterdir())
    assert not (computer.home / ".local/state/iv/undo").exists()


def test_edits_many_files_as_one_text(iv, folder):
    """`:cedit` with what `:grep` has found there."""
    computer = computer_with_project(folder, iv)
    (computer.home / "app/src/other.py").write_text("print('hello again')\n")
    session = open_there(iv, computer, "~/app/notes.txt", rows=30, columns=120)
    session.wait_for("remember the milk")
    session.type(":grep hello\r")
    session.wait_for("other.py")
    session.type(":cedit\r")
    # Keys only wait for the first place, and `:%s` changes what is there.
    session.wait_for("2 places in 2 files")
    session.type(":%s/hello/good morning/\r:w\r")
    for name in ["main.py", "other.py"]:
        wait_until(lambda: "good morning" in (computer.home / "app/src" / name).read_text())
    quit_without_saving(session)


def test_programs_of_this_computer_open_files_of_this_computer(iv, folder):
    """`iv ctl` runs here. What it calls `local.txt` isn't a file on the other computer, even if there is one."""
    # On macOS, the folder has two names. iv writes `~` only if both are the same one.
    computer = computer_with_project(folder.resolve(), iv)
    (computer.here / "local.txt").write_text("on this computer\n")
    (computer.home / "local.txt").write_text("on the other one\n")
    with ctl.sockets() as variables:
        session = ctl.start(iv, computer.here, ["ssh://web/~/app/notes.txt"], {**computer.variables, **variables})
        session.wait_for("remember the milk")
        assert ctl.ctl(iv, computer.here, variables, "open", "local.txt") == (0, "", "")
        session.wait_for("on this computer")
        session.wait_for("here:~/local.txt")
        quit_without_saving(session)


def test_settings_are_from_here(iv, folder):
    computer = computer_with_project(folder, iv)
    (computer.here / "iv").mkdir()
    (computer.here / "iv/init.lua").write_text("iv.opt.number = true\n")
    (computer.home / ".config/iv").mkdir(parents=True)
    (computer.home / ".config/iv/init.lua").write_text("error('not these')\n")
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("1 remember the milk")
    # Only the end, because folders for tests have long names on macOS.
    session.type(":!pwd | grep -o 'home/app$'\r")
    session.wait_until(lambda screen: "home/app" in [line.strip() for line in screen.lines()], "the folder on the other computer")
    quit_without_saving(session)


def archive_of(iv, folder):
    """The downloads of a release, with this iv."""
    systems = {"Linux x86_64": "linux-x86_64", "Linux aarch64": "linux-arm64", "Darwin arm64": "macos-arm64"}
    system = f"{platform.system()} {platform.machine()}"
    version = os.popen(f"'{iv}' --version").read().split()[1]
    folder.mkdir()
    name = f"iv-{version}-{systems[system]}.tar.gz"
    with tarfile.open(folder / name, "w:gz") as archive:
        archive.add(iv, "bin/iv")
    (folder / "checksums.txt").write_text(f"{hashlib.sha256((folder / name).read_bytes()).hexdigest()}  {name}\n")
    return version, name


def test_asks_before_it_installs(iv, folder):
    computer = computer_with_project(folder, None)
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("Put it there")
    session.type("\r")
    session.wait_for("Nothing was changed")
    assert session.exit_code() == 1
    assert not (computer.home / ".cache").exists()

    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("Put it there")
    session.type("y\r")
    session.wait_for("remember the milk", seconds=20)
    quit_without_saving(session)
    # The next time, there is no question.
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("remember the milk")
    quit_without_saving(session)
    assert len(list((computer.home / ".cache/iv").glob("*/iv"))) == 1


def test_downloads_iv_for_another_system(iv, folder):
    """This computer says that it is a Mac of a kind that doesn't exist, so its own iv can't be the right one."""
    computer = computer_with_project(folder, None)
    uname = folder / "bin/uname"
    uname.write_text("#!/bin/sh\necho Darwin m68k\n")
    uname.chmod(0o755)
    version, name = archive_of(iv, folder / "downloads")
    computer.variables["IV_DOWNLOADS"] = f"file://{folder}/downloads"
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("Put it there")
    session.type("y\r")
    session.wait_for("remember the milk", seconds=20)
    quit_without_saving(session)

    # A download that somebody has changed never gets there.
    shutil.rmtree(computer.home / ".cache")
    shutil.rmtree(computer.here / ".cache")
    with open(folder / "downloads" / name, "ab") as archive:
        archive.write(b"more")
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("Put it there")
    session.type("y\r")
    session.wait_for("is damaged")
    assert session.exit_code() == 2
    assert not (computer.home / ".cache").exists()


def test_says_why_it_cannot_connect(iv, folder):
    computer = computer_with_project(folder, iv)
    computer.cut()
    session = open_there(iv, computer, "~/app/notes.txt")
    session.wait_for("Connection refused")
    session.wait_for("Can't connect to web")
    assert session.exit_code() == 2
    for arguments, problem in [
        (["ssh://web/a", "ssh://db/b"], "One iv works on one computer"),
        (["ssh://-oProxyCommand=x/a"], "-oProxyCommand"),
        (["ssh://web:x/a"], "x is no port"),
        (["--headless", "-c", "w", "ssh://web/a"], "only works on files of this computer"),
    ]:
        session = Session(iv, arguments, computer.here, variables=computer.variables)
        session.wait_for(problem)
        assert session.exit_code() == 2


def test_reviews_changes_there(iv, folder):
    computer = computer_with_project(folder, iv)
    app = computer.home / "app"
    shutil.rmtree(app / ".git")
    git(app, "init", "-q")
    git(app, "add", ".")
    git(app, "commit", "-qm", "Start")
    (app / "notes.txt").write_text("remember the tea\n")
    (app / "new.txt").write_text("a new file\n")
    session = open_there(iv, computer, "~/app/src/main.py")
    session.wait_for("def start")
    session.type(":gitreview\r")
    session.wait_for("2 changes in 2 files")
    session.wait_for("- remember the milk")
    session.type(":gitstage\r")
    session.wait_for("1 change in 1 file")
    session.type(":gitrestore\r")
    session.wait_for("Nothing is left to review")
    session.type(":w\r")
    session.wait_for("Saved 1 file")
    quit_without_saving(session)
    assert git(app, "status", "--short") == "A  new.txt\n"
