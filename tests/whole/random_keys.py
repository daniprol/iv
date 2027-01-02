"""Presses random keys. iv may do anything with them, except stop or hang.

The tests press the same keys in every run, because each starts from a fixed number. To look for more, for example after
a change in `vim`, run this file. It tries new keys for a minute, and shortens those that stop iv to the few that matter:

    python3 tests/whole/random_keys.py target/iv
"""

import os
import random
import re
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2] / "tools"))
from session import Session  # noqa: E402

KEYS = 400
SECONDS_TO_SEARCH = 60
TEXT = "fn main() {\n\tlet x = b.txt:1\n}\n\nhéllo 漢字 👍\n" * 30

# The long code for Escape. The short one is also how other codes start: followed by a letter at once, it means Alt, or
# the start of a message from the terminal.
ESCAPE = "\x1b[27u"
# No `Z`: `ZZ` and `ZQ` quit.
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXY0123456789 \"'`.,;<>()[]{}$^%#*@~&|+-=_/?\\é漢👍"
CTRL = "abdefghjklnoprtuvwxy"
NAMED = [ESCAPE, "\r", "\t", "\x7f", "\x1b[A", "\x1b[B", "\x1b[C", "\x1b[D", "\x1b[5~", "\x1b[6~", "\x1b[H", "\x1b[F", "\x1b[3~", "\x1bOP", "\x1e"]
# Ways to go somewhere, and `gc` in some of them.
SEARCHES = ["gcc", "Vjgc", "gcip", "dgc", "gcgc", "/let\r", "?\\a\\+\r", "/$\r", "/}\\n\\zs\r", "/é/e;?l?+1\r", "gn", "gN"]
# No `:` among the letters: a random command could write files or start programs.
LINE_COMMANDS = [
    ":%s/e/\\r/g\r", ":%s/\\w\\+/<&>/gc\r", ":.,+3d\r", ":g/l/t.\r", ":v/x/m0\r", ":%norm A;\r", ":%sort u\r", ":2;+2j\r", ":%>\r",
    ":g/^$/d\r", ":%s/\\n//\r", ":pu\r", ":u\r", ":$\r", "&", "g&", ":.,$retab! 3\r", ":%!sort\r", "!!cat -n\r", "!jtr a-z b-za\r", ":r !echo é; echo x\r", ":!seq 30\r", ":!false\r",
    ":%!cat /nowhere\r", ":r a.txt\r", ":2w! b.txt\r", ":w !wc\r", ":%s/e/é", ":g/f/", "\x03", ":e a.txt | 3d\r",
]
COMMANDS = [":split\r", ":vsplit\r", ":close\r", ":bd!\r", ":only\r", ":new\r", ":nonsense\r", ":help\r", ":e a.txt\r", ":e b.txt\r", "gf", ":e b.md\r", ":preview\r", ":present\r", " m", ":terminal cat\r"]
TYPED_BEFORE = ["q:", "q/", "q:k\r", ":s/e/x\x06", "/le\x06\r", ":\t", ":\t\t\x19", ":e \t", ":e \t\t/", ":set \t\r", ":set ts=3 nu\r", ":setl sw=3\r", ":!ls \t"]
PLACES = [
    ":grep -F let\r", ":cope\r", ":cope\rj\r", "]q", "[q", "]Q", ":cdo s/l/é/\r", ":cfdo 2d\r", ":cdo norm Ax\r", ":colder\r", ":cnewer\r", ":ccl\r",
    ":cedit\r", ":cedit 0\r", ":cope\ri",
]
EVERYDAY = [
    ":marks\r", ":marks\r\r", ":jumps\r\r", ":changes\r", ":reg\r", ":reg\r\r", ":his\r", ":his /\r", ":res 3\r", ":res -2\r", ":vert res +4\r", ":vert sp\r",
    ":winc l\r", ":winc =\r", ":windo set nu\r", ":bufdo 1d\r", ":bufdo norm Ax\r", ":enew\r", ":up\r", ":sav c.txt\r", ":sav! b.txt\r", ":earlier 9s\r", ":later 9s\r",
    ":earlier f\r", ":earlier 30\r", ":later 30\r", ":%ce 40\r", ":%ri 30\r", ":%le 3\r", ":as\r", ":cd iv\r", ":cd -\r", ":pwd\r", ":ls\r", ":lua =iv\r", ":sil! s/q/x/\r",
]
# What goes from a program back to iv.
LEAVE_TERMINAL = "\x1c\x0e"
# Scripts that change the text while somebody types, and keymaps that start like others.
SETTINGS = """
iv.opt.timeoutlen = 1
for _, keys in ipairs({ "g", "gg", "d", "dw", "j", "jj", "ji", "x", "xp" }) do
  iv.keymap.set({ "n", "v" }, keys, function() iv.cmd("w") iv.api.insert(keys) end)
end
iv.keymap.set("n", "y", function() iv.motion() iv.key() end)
iv.keymap.set("i", "jk", "<Esc>")
iv.keymap.set("i", "ab", ":w<CR>")
iv.keymap.set("o", "iw", "$")
iv.on("before_save", function(event)
  event.buffer:replace(0, math.min(1, event.buffer:length()), "")
  iv.run({ "true" })
end)
iv.on("edit", function() iv.cmd("w") end)
"""
SIZES = [(24, 80), (5, 12), (50, 160), (2, 3)]


def random_steps(number):
    """Keys, and now and then a new size of the terminal. The same for the same number."""
    choose = random.Random(number)
    for i in range(KEYS):
        if i % 50 == 0:
            yield choose.choice(SIZES)
        yield random_key(choose)


def random_key(choose):
    kind = choose.random()
    if kind < 0.70:
        return choose.choice(LETTERS)
    if kind < 0.85:
        return choose.choice(NAMED)
    if kind < 0.95:
        return chr(ord(choose.choice(CTRL)) - ord("a") + 1)
    if kind < 0.96:
        return LEAVE_TERMINAL
    if kind < 0.97:
        return ESCAPE + choose.choice(SEARCHES)
    if kind < 0.975:
        return ESCAPE + choose.choice(TYPED_BEFORE)
    if kind < 0.98:
        return ESCAPE + choose.choice(PLACES)
    if kind < 0.985:
        return ESCAPE + choose.choice(LINE_COMMANDS)
    if kind < 0.99:
        return ESCAPE + choose.choice(EVERYDAY)
    return ESCAPE + choose.choice(COMMANDS)


def problem_after(iv, folder, steps, settings=""):
    """Takes the steps, and quits. Answers what went wrong, if anything."""
    (folder / "a.txt").write_text(TEXT)
    # The tree of files can rename and delete what is next to this folder. view/tree_tests.blood presses random keys in it, without a disk.
    (folder / "iv").mkdir(exist_ok=True)
    (folder / "iv/init.lua").write_text("iv.keymap.set('n', '<C-n>', 'j')\n" + settings)
    (folder / "b.md").write_text("# Title\n\nSome *words* 漢字 and [a link](a.txt).\n\n```\ncode\n```\n\n- [ ] one\n" * 10)
    session = Session(iv, ["a.txt"], folder)
    session.wait_for("fn main")
    try:
        for i, step in enumerate(steps):
            if isinstance(step, tuple):
                session.resize(*step)
            else:
                session.type(step)
            # Let it draw now and then, and not only after the last key.
            if i % 10 == 0:
                session.read_what_is_there()
        session.resize(24, 80)
        # Ctrl-C ends a macro that calls itself. Some keys wait for two more, and each of those can be an Escape.
        session.type("\x03" + LEAVE_TERMINAL + ESCAPE * 4 + ":qa!\r")
    except OSError:
        pass  # iv has closed the terminal. The exit code says why.
    try:
        code = session.exit_code(seconds=5)
    except AssertionError as error:
        return str(error)
    if code == 0:
        return None
    reason = re.search(r"blood trap: [^\r\n\x1b]*", session.last_output.decode(errors="replace"))
    return f"iv stopped with the exit code {code}. {reason[0] if reason else ''}"


def press_random_keys(iv, folder, number, settings=""):
    steps = list(random_steps(number))
    problem = problem_after(iv, folder, steps, settings)
    assert problem is None, f"{problem}\nAfter these keys and sizes: {steps}"


def test_random_keys_1(iv, folder):
    press_random_keys(iv, folder, 1)


def test_random_keys_2(iv, folder):
    press_random_keys(iv, folder, 2)


def test_random_keys_3(iv, folder):
    press_random_keys(iv, folder, 3)


def test_random_keys_4(iv, folder):
    press_random_keys(iv, folder, 4)


def test_random_keys_with_scripts(iv, folder):
    press_random_keys(iv, folder, 5, SETTINGS)


# Looking for more


def problem_in_new_folder(iv, steps, settings):
    with tempfile.TemporaryDirectory() as folder:
        return problem_after(iv, Path(folder), steps, settings)


def first_line(problem):
    return problem.splitlines()[0] if problem else ""


def shortened(iv, steps, settings, problem):
    """Leaves out as many steps as possible, first many at once and then one by one, as long as the problem stays."""
    size = len(steps) // 2
    while size > 0:
        start = 0
        while start < len(steps):
            fewer = steps[:start] + steps[start + size:]
            if first_line(problem_in_new_folder(iv, fewer, settings)) == first_line(problem):
                steps = fewer
            else:
                start += size
        size //= 2
    return steps


def search(iv):
    end = time.monotonic() + SECONDS_TO_SEARCH
    number = time.time_ns()
    found = set()
    while time.monotonic() < end:
        number += 1
        steps = list(random_steps(number))
        settings = SETTINGS if number % 2 else ""
        problem = problem_in_new_folder(iv, steps, settings)
        # The same problem comes up again and again. Once is enough.
        if problem and first_line(problem) not in found:
            found.add(first_line(problem))
            with_scripts = " with the scripts in SETTINGS" if settings else ""
            print(f"{problem}\n    after {shortened(iv, steps, settings, problem)}{with_scripts}\n", flush=True)
    print(f"Found {len(found)} problems in {SECONDS_TO_SEARCH} seconds.")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(search(os.path.abspath(sys.argv[1])))
