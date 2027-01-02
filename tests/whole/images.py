"""Images in the terminal: it shows them or says what they are, and never changes them."""

import struct
import zlib

from session import Session
from terminals import WINDOWS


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
    assert file.read_text() == " text again\n"


def in_kitty(iv, file, folder):
    return Session(iv, [file], folder, name="kitty(0.40.0)", cell=(10, 20))


def size_of_png(content):
    assert content.startswith(b"\x89PNG")
    return struct.unpack(">II", content[16:24])


def test_shows_the_image_in_kitty(iv, folder):
    if WINDOWS:
        return  # It keeps the codes for images to itself.
    (folder / "white.png").write_bytes(png(300, 200))
    session = in_kitty(iv, "white.png", folder)
    session.wait_until(lambda screen: screen.shown_images, "the image")
    session.wait_for("100%")
    [(number, _)], [place] = session.screen.shown_images.keys(), session.screen.shown_images.values()
    assert size_of_png(session.screen.images[number]) == (300, 200)
    # The window has 800 × 440 pixels above its status line, so 250 are free on the left and 120 above.
    assert (place["column"], place["X"], place["row"], place["Y"]) == (25, "0", 6, "0")
    assert "PNG" not in session.screen.text()
    session.type(":q\r")
    assert session.exit_code() == 0


def test_shows_a_part_of_a_large_image_in_kitty(iv, folder):
    if WINDOWS:
        return  # It keeps the codes for images to itself.
    (folder / "white.png").write_bytes(png(3000, 2000))
    (folder / "words.txt").write_text("some words")
    session = in_kitty(iv, "white.png", folder)
    session.wait_until(lambda screen: screen.shown_images, "the image")
    session.type("1")
    # The window has 800 × 440 pixels, and we send some more around it, so that a small move needs no new ones.
    session.wait_until(lambda screen: any(size_of_png(image)[0] >= 800 for image in screen.images.values()), "a part of the image")
    assert all(size_of_png(image)[0] < 3000 for image in session.screen.images.values())
    session.type(":e words.txt\r")
    session.wait_for("some words")
    session.wait_until(lambda screen: not screen.images, "a terminal without images")
    session.type(":q\r")
    assert session.exit_code() == 0


def test_shows_the_image_again_when_the_size_changes(iv, folder):
    if WINDOWS:
        return  # It keeps the codes for images to itself.
    (folder / "white.png").write_bytes(png(3000, 2000))
    session = in_kitty(iv, "white.png", folder)
    session.wait_until(lambda screen: screen.shown_images, "the image")
    session.resize(12, 30)
    # 30 columns have 300 pixels, and there is a little room around the image.
    session.wait_until(lambda screen: [(264, 176)] == [size_of_png(image) for image in screen.images.values()], "a smaller image")
    session.type(":q\r")
    assert session.exit_code() == 0
