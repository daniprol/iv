"""Presses random keys. iv may do anything with them, except stop or hang.

The keys are the same in every run, because each test starts from a fixed number. So if one of these fails, it fails again.
"""

import random

from session import Session

KEYS = 400
# The long code for Escape. The short one is also how other codes start: followed by a letter at once, it means Alt, or
# the start of a message from the terminal.
ESCAPE = "\x1b[27u"
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 \"'`.,;<>()[]{}$^%#*@~&|+-=_\\é漢👍"
CTRL = "abdefghjklnoprtuvwxy"
NAMED = [ESCAPE, "\r", "\t", "\x7f", "\x1b[A", "\x1b[B", "\x1b[C", "\x1b[D", "\x1b[5~", "\x1b[6~", "\x1b[H", "\x1b[F", "\x1b[3~"]
# No `:` among the letters: a random command could write files or start programs.
COMMANDS = [":split\r", ":vsplit\r", ":close\r", ":only\r", ":new\r", ":nonsense\r", ":e a.txt\r"]
SIZES = [(24, 80), (5, 12), (50, 160), (2, 3)]


def random_key(choose):
    kind = choose.random()
    if kind < 0.70:
        return choose.choice(LETTERS)
    if kind < 0.85:
        return choose.choice(NAMED)
    if kind < 0.95:
        return chr(ord(choose.choice(CTRL)) - ord("a") + 1)
    return ESCAPE + choose.choice(COMMANDS)


def press_random_keys(iv, folder, number):
    (folder / "a.txt").write_text("fn main() {\n\tlet x = 1\n}\n\nhéllo 漢字 👍\n" * 30)
    choose = random.Random(number)
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("fn main")
    keys = [random_key(choose) for _ in range(KEYS)]
    try:
        for i, key in enumerate(keys):
            if i % 50 == 0:
                session.resize(*choose.choice(SIZES))
            session.type(key)
            # Let it draw now and then, and not only after the last key.
            if i % 10 == 0:
                session.read_what_is_there()
        session.resize(24, 80)
        session.type(f"{ESCAPE}{ESCAPE}:qa!\r")
        assert session.exit_code() == 0, "iv stopped"
    except (AssertionError, OSError) as problem:
        raise AssertionError(f"{problem}\nAfter these keys: {keys}") from problem


def test_random_keys_1(iv, folder):
    press_random_keys(iv, folder, 1)


def test_random_keys_2(iv, folder):
    press_random_keys(iv, folder, 2)


def test_random_keys_3(iv, folder):
    press_random_keys(iv, folder, 3)


def test_random_keys_4(iv, folder):
    press_random_keys(iv, folder, 4)
