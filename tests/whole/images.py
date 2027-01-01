"""Images in the terminal: it says what they are, and never changes them."""

import struct
import zlib

from session import Session


def png(width, height):
    """A white image."""
    def part(name, content):
        return struct.pack(">I", len(content)) + name + content + struct.pack(">I", zlib.crc32(name + content))

    rows = (b"\0" + b"\xff" * width * 3) * height
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", header) + part(b"IDAT", zlib.compress(rows)) + part(b"IEND", b"")


def test_says_what_an_image_is(iv, folder):
    (folder / "white.png").write_bytes(png(300, 200))
    session = Session(iv, ["white.png"], folder)
    session.wait_for("PNG, 300 × 200 pixels")
    session.type("x")
    session.wait_for("there is no text to change")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_never_writes_over_an_image(iv, folder):
    file = folder / "white.png"
    file.write_bytes(png(300, 200))
    session = Session(iv, ["white.png"], folder)
    session.wait_for("300 × 200")
    # Without an image these would change the text, and save it.
    session.type("ihello\x1bdd:w!\r")
    session.wait_for("nothing to save")
    session.type(":wq\r")
    assert session.exit_code() == 0
    assert file.read_bytes() == png(300, 200)


def test_follows_a_program_that_exports_an_image(iv, folder):
    """It may be a text, an image or broken in between."""
    file = folder / "drawing"
    file.write_text("not an image yet")
    session = Session(iv, ["drawing"], folder)
    session.wait_for("not an image yet")
    file.write_bytes(png(30, 20))
    session.wait_for("30 × 20")
    file.write_bytes(png(40, 20)[:20])
    session.wait_for("the file is damaged")
    file.write_text("a text again")
    session.wait_for("a text again")
    session.type("0x:wq\r")
    assert session.exit_code() == 0
    assert file.read_text() == " text again"
