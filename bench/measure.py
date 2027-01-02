"""Runs an editor once in a terminal of its own, and measures something.

Everything works for iv, Neovim and Helix in the same way: `i` starts typing, and `:q!` quits.
"""

import sys
import time
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "tools"))
from session import Session  # noqa: E402

KEYS = 1000
KEYS_AT_END = 150
PLUGINS = 50
LINE = "let some_name = another_name + 12345\n"


@dataclass
class Editor:
    name: str
    program: str
    # Where it looks for settings, in the folder for the settings of all programs, and what we write there: line numbers,
    # and one key of our own.
    settings_file: str
    settings: str
    # What is on the screen while somebody types.
    insert_mode: str


def iv(program):
    return Editor(
        "iv", program, "iv/init.lua",
        "iv.opt.number = true\niv.keymap.set('n', '<C-q>', function() iv.cmd('quit') end)\n",
        "INSERT",
    )


def prepare(folder, editors):
    """Makes the settings, and the files that the other functions open."""
    for editor in editors:
        settings = folder / editor.settings_file
        settings.parent.mkdir(exist_ok=True)
        settings.write_text(editor.settings)
    (folder / "small.txt").write_text("port = 8080\n" * 20)
    for name in ["1_mb.txt", "1_mb.ts"]:
        (folder / name).write_text(LINE * (1_000_000 // len(LINE)))
    (folder / "100_mb.txt").write_text(LINE * (100_000_000 // len(LINE)))
    prepare_plugins(folder / "with_plugins", editors[0].settings)


def prepare_plugins(folder, settings):
    """A home folder for iv with 50 plugins that wait, each for a key, a command and a file type."""
    for name in ["iv", ".local/share/iv/plugins"]:
        (folder / name).mkdir(parents=True)
    commit = "0123456789" * 4
    lock = ""
    for i in range(PLUGINS):
        name = f"plugin{i}"
        source = f"https://github.com/ada/{name}"
        letters = "abcdefghij"[i // 10] + "abcdefghij"[i % 10]
        settings += f"iv.pack.add('{source}', {{ keys = {{ '<Space>{letters}' }}, commands = {{ 'plugin{letters}' }}, filetypes = {{ 'go' }} }})\n"
        lock += f"{name} {commit} * {source}\n"
        git = folder / ".local/share/iv/plugins" / name / ".git"
        git.mkdir(parents=True)
        (git / "HEAD").write_text(commit + "\n")
    (folder / "iv/init.lua").write_text(settings)
    (folder / "iv/plugins.lock").write_text(lock)
    (folder / "small.txt").write_text("port = 8080\n" * 20)


def start(editor, folder):
    """Milliseconds from the start of the program until the text of a small file is on the screen."""
    return first_picture(editor, folder, "small.txt", "port = 8080")


def start_with_plugins(editor, folder):
    """How many milliseconds later the same is there with 50 plugins that wait."""
    return start(editor, folder / "with_plugins") - start(editor, folder)


def start_large(editor, folder):
    return first_picture(editor, folder, "100_mb.txt", "some_name")


def first_picture(editor, folder, file, text):
    session = Session(editor.program, [file], folder)
    session.wait_for(text)
    milliseconds = (session.drawn - session.started) * 1000
    quit_without_saving(editor, session)
    return milliseconds


def memory(editor, folder):
    """The most that the program had at any time, in MB."""
    session = Session(editor.program, ["small.txt"], folder)
    session.wait_for("port = 8080")
    quit_without_saving(editor, session)
    # Linux counts in KB, macOS in bytes.
    return session.usage.ru_maxrss / (1_000_000 if sys.platform == "darwin" else 1_000)


def start_typing_large(editor, folder):
    """Milliseconds from the start until a letter is in the text, if somebody types at once."""
    session = Session(editor.program, ["100_mb.txt"], folder, columns=100)
    session.type("i@")
    session.wait_for("@let some_name", seconds=60)
    milliseconds = (session.drawn - session.started) * 1000
    # The letter can arrive before the rest of the picture, and quitting looks at the mode.
    session.wait_for(editor.insert_mode)
    quit_without_saving(editor, session)
    return milliseconds


def keys(editor, folder, file="1_mb.txt"):
    """Milliseconds from each key until its letter is on the screen."""
    session = Session(editor.program, [file], folder, rows=40, columns=100)
    session.wait_for("some_name")
    session.type("i")
    session.wait_for(editor.insert_mode)
    times = []
    typed = ""
    for i in range(KEYS):
        # Start a new line now and then, so that the letter stays on the screen.
        if i % 50 == 49:
            row = session.screen.row + 1
            session.type("\r")
            session.wait_until(lambda screen: screen.row == row, "a new line")
            typed = ""
        typed += "@#%&"[i % 4]
        times.append(type_letter(session, typed))
    quit_without_saving(editor, session)
    return times


def keys_in_code(editor, folder):
    """The same in TypeScript, where Tree-sitter reads the text again after each key."""
    return keys(editor, folder, "1_mb.ts")


def keys_at_end(editor, folder):
    """The same in the last line of a file of 100 MB, in a large window. So iv has to find many lines that are far from
    the start."""
    session = Session(editor.program, ["100_mb.txt"], folder, rows=60, columns=200)
    session.wait_for("some_name")
    session.type("Gi")
    # The last number on the screen.
    session.wait_for(str(100_000_000 // len(LINE)), seconds=60)
    session.wait_for(editor.insert_mode)
    # No more than fit in one line.
    typed = ["@#%&"[i % 4] for i in range(KEYS_AT_END)]
    times = [type_letter(session, "".join(typed[: i + 1])) for i in range(KEYS_AT_END)]
    quit_without_saving(editor, session)
    return times


def type_letter(session, typed):
    """Types the last letter of `typed` at the start of a line that has the others already. Answers the milliseconds
    until it is on the screen."""
    before = time.perf_counter()
    session.type(typed[-1])
    session.wait_until(lambda screen: f" {typed}let some_name" in screen.lines()[screen.row], typed)
    return (session.drawn - before) * 1000


def quit_without_saving(editor, session):
    if editor.insert_mode in session.screen.text():
        session.type("\x1b")
        session.wait_until(lambda screen: editor.insert_mode not in screen.text(), "Normal mode")
    session.type(":q!\r")
    session.exit_code()
