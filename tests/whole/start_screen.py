"""What iv shows when nobody has said what to open."""

import os
from pathlib import Path

from files import wait_until
from session import Session
from terminals import WINDOWS, make_program

LOGO = (Path(__file__).parents[2] / "art/logo.txt").read_text().splitlines()


def test_starts_with_the_logo(iv, folder):
    """The one from `art/logo.txt`, until somebody types."""
    session = Session(iv, [], folder)
    session.wait_for("Open a folder")
    lines = session.screen.lines()
    for part in LOGO:
        assert any(part in line for line in lines), session.picture()
    session.type("ihello")
    session.wait_for("hello")
    assert "█" not in session.screen.text(), session.picture()
    session.type("\x1b:q!\r")
    assert session.exit_code() == 0


def test_shows_no_logo_with_a_file(iv, folder):
    """Also if the file is empty, new, or can't be read."""
    (folder / "empty.txt").write_text("")
    (folder / "image").symlink_to("image")
    for name in ["empty.txt", "new.txt", "image"]:
        session = Session(iv, [name], folder)
        session.wait_for("NORMAL")
        session.type("i")
        session.wait_for("INSERT")
        session.type("\x1b")
        session.wait_for("NORMAL")
        assert "█" not in session.screen.text(), session.picture()
        session.type(":q!\r")
        assert session.exit_code() == 0


def test_goes_back_to_a_project(iv, folder):
    """One iv opens a file. The next one, in another folder, goes to another file of the same project."""
    project = folder / "garden"
    (project / ".git").mkdir(parents=True)
    (project / "roses.txt").write_text("red\n")
    (project / "tulips.txt").write_text("yellow\n")
    first = Session(iv, ["garden/roses.txt"], folder)
    first.wait_for("red")
    first.type(":q\r")
    assert first.exit_code() == 0
    assert WINDOWS or (folder / "state/iv/recent").stat().st_mode & 0o777 == 0o600
    second = Session(iv, [], folder)
    second.wait_for("Projects       garden")
    # It is chosen already, because it was open last.
    second.type("\r")
    second.wait_for("Go on with")
    second.type("\x10tu\r")
    second.wait_for("yellow")
    second.wait_for("NORMAL  tulips.txt")
    second.type(":q\r")
    assert second.exit_code() == 0


def test_goes_through_the_rows(iv, folder):
    """Also with keys that come before iv has read what was open before."""
    (folder / "notes.txt").write_text("milk\n")
    first = Session(iv, ["notes.txt"], folder)
    first.wait_for("milk")
    first.type(":projects ~/.\r:qa\r")
    assert first.exit_code() == 0
    for name in ("garden", "shed"):
        (folder / name).mkdir()
        session = Session(iv, [name], folder)
        session.wait_for("?")
        session.type(":qa\r")
        assert session.exit_code() == 0
    session = Session(iv, [], folder)
    session.type("j\r")
    session.wait_for("~/garden ")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_knows_a_home_folder_behind_a_link(iv, folder):
    """On some computers `/home` leads to `/var/home`. It is still the home folder, so nothing offers to open it as a project."""
    (folder / "real").mkdir()
    home = folder / "home"
    try:
        home.symlink_to("real")
    except OSError:
        # Windows only lets some users make links.
        return
    (home / "shed").mkdir()
    session = Session(iv, [], home)
    session.wait_for("Open a folder")
    assert "This folder" not in session.screen.text()
    session.type(":projects shed\r")
    session.wait_for("~/shed ")
    session.type(f":e {home}/notes.txt\r")
    session.wait_for("~/notes.txt")
    session.type(":qa\r")
    assert session.exit_code() == 0


def test_finds_a_folder(iv, folder):
    """With a few letters of its name, and without what is inside of projects."""
    (folder / "code/garden/.git").mkdir(parents=True)
    (folder / "code/garden/rakes").mkdir()
    (folder / "code/garden/roses.txt").write_text("red\n")
    session = Session(iv, [], folder, columns=110)
    session.wait_for("Space p")
    session.type(" pgar")
    # In the preview.
    session.wait_for("roses.txt")
    assert "garden  ~/code" in session.screen.text()
    session.type("\x15rakes")
    session.wait_for("Nothing matches.")
    session.type("\x15gar\r")
    session.wait_for("Ctrl-P         finds a file here")
    session.wait_for("roses.txt")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_opens_a_project_on_the_desktop(iv, folder):
    """It starts `iv-window` in the folder of the project. This one only writes down where it was started."""
    if WINDOWS:
        return  # Only a real program can have this name there. tests/desktop/try_window.ps1 tries that one.
    for name in ["garden", "shed", "programs"]:
        (folder / name).mkdir()
    new, started = str(folder / "new"), str(folder / "started")
    make_program(folder / "programs/iv-window", f"import os\nopen({new!r}, 'w').write(os.getcwd())\nos.rename({new!r}, {started!r})\n")
    os.environ["PATH"] = f"{folder / 'programs'}{os.pathsep}{os.environ['PATH']}"
    session = Session(iv, [], folder)
    session.wait_for("Open a folder")
    for name in ["garden", "shed"]:
        session.type(f":projects ~/{name}\r")
        session.wait_for(f"~/{name} ")
    session.type(":projects\r")
    session.wait_for("Open a folder")
    session.type("garden\x16")
    wait_until((folder / "started").exists)
    assert os.path.realpath((folder / "started").read_text()) == os.path.realpath(folder / "garden")
    session.type(":q\r")
    assert session.exit_code() == 0
