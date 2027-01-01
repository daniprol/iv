"""Themes: the colours of iv, and the list that shows them."""

from session import Session


def test_colours_the_cursor_and_gives_it_back(iv, folder):
    """A white cursor can't be seen in a light theme, so the terminal's cursor has a colour too. The shell gets the old one."""
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text('iv.opt.theme = "gruvbox-light"')
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    assert b"\x1b]12;#3c3836\x07" in session.last_output
    session.type(":q\r")
    assert session.exit_code() == 0
    assert b"\x1b]112\x07" in session.last_output


def test_shows_a_theme_while_it_is_selected(iv, folder):
    """Escape brings the colours of the terminal back, also those of the cursor."""
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":theme\rnord")
    session.wait_for("1 of ")
    session.wait_until(lambda _: b"\x1b]12;#d8dee9\x07" in session.last_output, "the cursor of nord")
    session.type("\x1b")
    session.wait_until(lambda _: b"\x1b]112\x07" in session.last_output, "the cursor of the terminal")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_says_which_theme_is_missing(iv, folder):
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.type(":theme nrod\r")
    session.wait_for("There is no theme nrod.")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_uses_shades_of_the_terminals_background(iv, folder):
    """Without a theme. Our test terminal says that it is black, and has 256 colours. Number 236 is a dark grey."""
    session = Session(iv, [], folder)
    session.wait_for("NORMAL")
    session.wait_until(lambda _: b"48;5;236" in session.last_output, "a dark grey status line")
    session.type(":q\r")
    assert session.exit_code() == 0
