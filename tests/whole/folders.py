"""Folders that people change like a text. Every test looks at the real files afterwards."""

import sys

from session import Session


def files_in(folder):
    """Every file below `folder`, with what it says."""
    return {str(file.relative_to(folder)): file.read_text() for file in folder.rglob("*") if file.is_file()}


def open_folder(iv, folder, names, rows=24):
    """iv with a folder of these files. Each file says its own first name, so that we can tell who is who."""
    work = folder / "work"
    work.mkdir()
    for name in names:
        (work / name).write_text(name)
    session = Session(iv, ["work"], folder, rows=rows)
    session.wait_for("NORMAL  work/")
    session.wait_for(sorted(names)[0])
    return session, work


def test_renames_a_hundred_files(iv, folder):
    """`:w` shows a list first. Nothing happens before `y`, and everything after it."""
    names = [f"photo{number:03}.jpeg" for number in range(100)]
    session, work = open_folder(iv, folder, names)
    # A column of 100 lines: `photo` becomes `holiday-`.
    session.type("\x16G4lcholiday-\x1b")
    session.wait_for("holiday-000.jpeg")
    session.type(":w\r")
    session.wait_for("Rename 100 files?")
    assert files_in(work) == {name: name for name in names}
    session.type("n")
    session.wait_for("No file has changed.")
    assert files_in(work) == {name: name for name in names}
    session.type(":w\r")
    session.wait_for("Rename 100 files?")
    session.type("y")
    session.wait_for("Renamed 100 files.")
    assert files_in(work) == {name.replace("photo", "holiday-"): name for name in names}
    # And back again, with undo.
    session.type("u:w\r")
    session.wait_for("Rename 100 files?")
    session.type("y")
    session.wait_for("Renamed 100 files.")
    session.type(":q\r")
    assert session.exit_code() == 0
    assert files_in(work) == {name: name for name in names}


def test_swaps_deletes_and_brings_back(iv, folder):
    session, work = open_folder(iv, folder, ["a", "b", "c"])
    session.type("ccb\x1bjcca\x1bjdd:w\r")
    session.wait_for("Delete 1 file, rename 2 files?")
    session.type("y")
    session.wait_for("Deleted 1 file, renamed 2 files.")
    assert files_in(work) == {"a": "b", "b": "a"}
    session.type("uuu:wq\r")
    session.wait_for("Rename 2 files, bring back 1 file?")
    session.type("y")
    assert session.exit_code() == 0
    assert files_in(work) == {"a": "a", "b": "b", "c": "c"}


def test_puts_deleted_files_in_the_trash(iv, folder):
    """In the one of the system: the home folder of this test has its own. Two files with the same name both stay."""
    trash = folder / (".Trash" if sys.platform == "darwin" else ".local/share/Trash/files")
    session, work = open_folder(iv, folder, ["a", "b"])
    session.type("dd:w\r")
    session.wait_for("to the trash")
    session.type("y")
    session.wait_for("Deleted 1 file.")
    assert files_in(trash) == {"a": "a"} and files_in(work) == {"b": "b"}
    (work / "a").write_text("another one")
    session.wait_until(lambda screen: screen.lines()[0].strip() == "a", "the new file")
    session.type("ggdd:w\r")
    session.wait_for("to the trash")
    session.type("y")
    session.wait_until(lambda screen: screen.lines()[0].strip() == "b" and "Deleted 1 file." in screen.text(), "the end of saving")
    assert files_in(trash) == {"a": "a", "a 2": "another one"} and files_in(work) == {"b": "b"}
    session.type(":q\r")
    assert session.exit_code() == 0


def test_changes_only_the_case_of_a_name(iv, folder):
    """On a Mac, `a` and `A` are the same file, so the new name seems to be there already."""
    session, work = open_folder(iv, folder, ["notes"])
    session.type("ccNotes\x1b:w\r")
    session.wait_for("Rename 1 file?")
    session.type("y")
    session.wait_for("Renamed 1 file.")
    assert files_in(work) == {"Notes": "notes"}
    session.type(":q\r")
    assert session.exit_code() == 0


def test_never_replaces_a_file(iv, folder):
    """Another program makes a file while somebody types its name. Both files stay."""
    session, work = open_folder(iv, folder, ["a", "b"])
    session.type("ccnew\x1b")
    session.wait_for("new")
    (work / "new").write_text("somebody else")
    session.type(":w\r")
    session.wait_for("new exists already")
    assert files_in(work) == {"a": "a", "b": "b", "new": "somebody else"}
    session.type(":q!\r")
    assert session.exit_code() == 0


def test_opens_files_and_goes_up(iv, folder):
    session, work = open_folder(iv, folder, ["a", "b"])
    session.type("j\r")
    session.wait_for("NORMAL  work/b")
    session.type(":folder\r")
    session.wait_for("NORMAL  work/ ")
    # The cursor is on the file that we come from, and a file that somebody is writing follows its new name.
    session.type("ccdocs/new.md\x1b:w\r")
    session.wait_for("Move 1 file?")
    session.type("y")
    session.wait_for("Moved 1 file.")
    assert files_in(work) == {"a": "a", "docs/new.md": "b"}
    session.type(":q\r")
    assert session.exit_code() == 0
