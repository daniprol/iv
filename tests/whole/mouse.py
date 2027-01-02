"""The mouse, with the codes that a terminal sends for it."""

import time

from session import Session

LEFT = 0
RIGHT = 2
MOVED = 32
WHEEL_DOWN = 65


def mouse(column, row, button=LEFT, is_down=True):
    """Columns and rows start at 1 here."""
    return f"\x1b[<{button};{column};{row}{'M' if is_down else 'm'}"


def drag(start, end):
    return mouse(*start) + mouse(*end, LEFT + MOVED) + mouse(*end, is_down=False)


def test_a_border_moves_and_selects_nothing(iv, folder):
    """The line between two windows follows the mouse, and so does a status line."""
    (folder / "a.txt").write_text("one two three\n" * 30)
    session = Session(iv, ["a.txt"], folder, rows=12, columns=51)
    session.wait_for("NORMAL")
    session.type(":vsplit\r")
    session.wait_for("│")
    session.type(drag((26, 3), (36, 3)))
    session.wait_until(lambda screen: screen.lines()[2].find("│") == 35, "the line between the windows at its new place")
    session.type(":split\r")
    session.wait_until(lambda screen: screen.text().count("a.txt") == 3, "three windows")
    row = next(row for row, line in enumerate(session.screen.lines(), 1) if "NORMAL" in line)
    session.type(drag((5, row), (5, row + 3)))
    session.wait_until(lambda screen: "NORMAL" in screen.lines()[row + 2], "the status line three rows lower")
    assert "VISUAL" not in session.screen.text()
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_the_text_follows_a_mouse_that_waits_below(iv, folder):
    """Without more codes from the terminal. When the button goes up, it stops."""
    (folder / "a.txt").write_text("".join(f"line {number}\n" for number in range(1, 200)))
    session = Session(iv, ["a.txt"], folder, rows=12, columns=50)
    session.wait_for("NORMAL")
    session.type(mouse(1, 3) + mouse(3, 11, LEFT + MOVED))
    session.wait_for("line 20")
    assert "VISUAL" in session.screen.text()
    session.type(mouse(3, 11, is_down=False))
    time.sleep(0.2)
    session.type("\x1b")
    session.wait_for("NORMAL")
    stopped = session.screen.text()
    session.type("l")
    time.sleep(0.3)
    session.type("h")
    time.sleep(0.1)
    session.wait_until(lambda screen: screen.text() == stopped, "the same text as when the button went up")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_d_and_a_click(iv, folder):
    """Deletes up to the click, and the status line doesn't wait for more."""
    (folder / "a.txt").write_text("one two three\n")
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("NORMAL")
    session.type("d")
    session.wait_for("PENDING")
    session.type(mouse(9, 1) + mouse(9, 1, is_down=False))
    session.wait_for("NORMAL")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "three\n"


def test_the_menu_of_the_right_button(iv, folder):
    """With the keys next to what they do. A click on a line of it does that."""
    (folder / "a.txt").write_text("one two\nthree\n")
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("NORMAL")
    session.type(mouse(5, 1) * 2 + mouse(5, 1, RIGHT))
    session.wait_for("Cut")
    row, line = next((row, line) for row, line in enumerate(session.screen.lines(), 1) if "Cut" in line)
    session.type(mouse(line.find("Cut") + 1, row))
    session.wait_for("NORMAL")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert (folder / "a.txt").read_text() == "one \nthree\n"


def test_two_clicks_open_a_file_in_the_picker(iv, folder):
    """And the wheel goes through the list."""
    for name in ["a.txt", "b.txt", "c.txt"]:
        (folder / name).write_text(f"this is {name}\n")
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text('iv.opt.bufferline = "multiple"\n')
    session = Session(iv, [], folder, rows=30, columns=120)
    session.wait_for("NORMAL")
    session.type("\x10.txt")
    session.wait_for("this is a.txt")
    row, line = next((row, line) for row, line in enumerate(session.screen.lines(), 1) if "│ ~/a.txt" in line)
    session.type(mouse(line.find("a.txt") + 1, row, WHEEL_DOWN))
    session.wait_for("this is b.txt")
    session.type(mouse(line.find("a.txt") + 1, row + 2) * 2)
    session.wait_for("NORMAL  c.txt")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_the_row_of_open_files(iv, folder):
    """A click shows a file, and the middle button closes it. The row is there only as long as two files are open."""
    middle = 1
    for name in ["a.txt", "b.txt"]:
        (folder / name).write_text(f"this is {name}\n")
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text('iv.opt.bufferline = "multiple"\n')
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("this is a.txt")
    session.type(":e b.txt\r")
    session.wait_until(lambda screen: screen.lines()[0].startswith(" a.txt  b.txt") and "this is b.txt" in screen.lines()[1], "the row")
    session.type(mouse(3, 1) + mouse(3, 1, is_down=False))
    session.wait_for("this is a.txt")
    session.type(mouse(10, 1, middle) + mouse(10, 1, middle, is_down=False))
    session.wait_until(lambda screen: "this is a.txt" in screen.lines()[0], "the text in the first row again")
    session.type(":q\r")
    assert session.exit_code() == 0
