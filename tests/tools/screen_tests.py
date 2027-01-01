"""Tests of the terminal that the other tests look at, `tools/screen.py`. Run by tools/check.sh."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "tools"))
from screen import Screen  # noqa: E402

# What a program writes on 3 rows of 6 columns, and what is there afterwards.
CASES = [
    ("letters, and a new line", "ab\r\ncd", ["ab", "cd", ""]),
    ("a new line alone goes straight down", "ab\ncd", ["ab", "  cd", ""]),
    ("a long line goes on in the next row", "abcdefgh", ["abcdef", "gh", ""]),
    ("the last column is free until the next letter", "abcdef\rX", ["Xbcdef", "", ""]),
    ("the cursor goes to a row and a column", "\x1b[2;3Hx\x1b[Hy", ["y", "  x", ""]),
    ("the cursor goes up, down, left and right", "\x1b[B\x1b[2Cx\x1b[A\x1b[3Dy", ["y", "  x", ""]),
    ("the rest of a line is cleared", "abcd\x1b[3G\x1b[K", ["ab", "", ""]),
    ("the screen is cleared", "abcd\x1b[2J", ["", "", ""]),
    ("the screen below is cleared", "ab\r\ncd\r\nef\x1b[2;2H\x1b[J", ["ab", "c", ""]),
    ("some letters are cleared", "abcd\x1b[2G\x1b[2X", ["a  d", "", ""]),
    ("letters move to the right", "abcd\x1b[2G\x1b[2@", ["a  bcd", "", ""]),
    ("letters move to the left", "abcd\x1b[2G\x1b[2P", ["ad", "", ""]),
    ("a letter is repeated", "a\x1b[3b", ["aaaa", "", ""]),
    ("the screen scrolls at its end", "a\r\nb\r\nc\r\nd", ["b", "c", "d"]),
    ("a part of the screen scrolls", "a\r\nb\r\nc\x1b[2;3r\x1b[S", ["a", "c", ""]),
    ("a part of the screen scrolls back", "a\r\nb\r\nc\x1b[1;2r\x1b[T", ["", "a", "c"]),
    ("lines are inserted", "a\r\nb\r\nc\x1b[2H\x1b[L", ["a", "", "b"]),
    ("lines are deleted", "a\r\nb\r\nc\x1b[H\x1b[2M", ["c", "", ""]),
    ("a wide letter takes two columns", "漢x\x1b[4Gy", ["漢xy", "", ""]),
    ("half of a wide letter can't stay", "漢\x1b[2Gx", [" x", "", ""]),
    ("a wide letter doesn't fit in the last column", "abcde漢", ["abcde", "漢", ""]),
    ("an accent joins its letter", "e\u0301x", ["e\u0301x", "", ""]),
    ("colours and titles are not text", "\x1b[1;38;5;12ma\x1b[0m\x1b]2;title\x07b", ["ab", "", ""]),
    ("the other screen hides this one, and gives it back", "ab\x1b[?1049hcd\x1b[?1049l", ["ab", "", ""]),
]


class ScreenTests(unittest.TestCase):
    def test_shows_what_a_terminal_would(self):
        for what, written, expected in CASES:
            with self.subTest(what):
                screen = Screen(3, 6)
                screen.feed(written.encode())
                self.assertEqual(screen.lines(), expected)

    def test_output_can_stop_anywhere(self):
        """A program's output arrives in parts of any length."""
        for what, written, expected in CASES:
            with self.subTest(what):
                screen = Screen(3, 6)
                for byte in written.encode():
                    screen.feed(bytes([byte]))
                self.assertEqual(screen.lines(), expected)

    def test_doesnt_guess(self):
        with self.assertRaises(ValueError):
            Screen(3, 6).feed(b"\x1b[5y")

    def test_says_where_the_cursor_is(self):
        screen = Screen(3, 6)
        screen.feed("漢\r\nab\x1b[6n\x1b[5n".encode())
        self.assertEqual((screen.row, screen.column), (1, 2))
        self.assertEqual(screen.answers, b"\x1b[2;3R\x1b[0n")

    def test_knows_when_a_picture_is_complete(self):
        screen = Screen(3, 6)
        screen.feed(b"\x1b[?2026hab")
        self.assertTrue(screen.is_half_drawn)
        screen.feed(b"\x1b[?2026l")
        self.assertFalse(screen.is_half_drawn)


if __name__ == "__main__":
    unittest.main()
