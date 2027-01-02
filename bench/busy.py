"""Measures iv while it has much to do: problems of thousands of files, changes in Git, many matches, a program that writes without end.

    python3 bench/busy.py target/iv                 shows the numbers
    python3 bench/busy.py target/iv target/main/iv  next to those of another iv

What is slow here is often something that looks through a whole list for each key. With a small file, nobody would notice. There are
no limits, because nobody has to wait for this in each pull request: run it before and after a change of these parts.
"""

import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import measure
from session import Session
from terminals import make_program

ROUNDS = 3
KEYS = 200
STEPS = 100
LINES = 20_000
FILES_WITH_PROBLEMS = 8_000
CLASS = """@sealed
export class Shop{0} extends Base {{
    /** What it costs. */
    private total{0}: number = {0};
    async cheapest(kind: string): Promise<Product | undefined> {{
        const found = this.products.filter((one) => one.kind === kind && one.price > {0});
        return /^a+$/.test(kind) ? undefined : `one ${{kind}} of ${{found.length}}`;
    }}
}}

"""


def prepare(folder, editor):
    """Makes a folder `busy` with everything that the other functions open. Nothing in it depends on the time of the day."""
    folder = folder / "busy"
    (folder / "iv").mkdir(parents=True)
    (folder / "iv/init.lua").write_text(editor.settings)
    (folder / "code.ts").write_text("".join(CLASS.format(i) for i in range(1_000_000 // len(CLASS.format(1000)))))
    (folder / "10_mb.txt").write_text(measure.LINE * (10_000_000 // len(measure.LINE)))
    # A server looks at files in a folder with a go.mod, and its name has to be `gopls`.
    (folder / "go.mod").write_text("module shop\n")
    (folder / "main.go").write_text("".join(f"var value_{i} = {i}\n" for i in range(LINES)))
    make_program(folder / "bin/gopls", f"import sys\nsys.path[:0] = {sys.path!r}\nimport busy\nbusy.serve()\n")
    changed = folder / "changed.txt"
    changed.write_text("".join(f"value {i}\n" for i in range(LINES)))
    for arguments in [["init", "-q"], ["add", "changed.txt"], ["commit", "-qm", "All"]]:
        subprocess.run(["git", "-c", "user.name=Ada", "-c", "user.email=ada@example.com", *arguments], cwd=folder, check=True)
    changed.write_text("".join(f"{'new ' if i % 10 == 0 else ''}value {i}\n" for i in range(LINES)))


def scrolling(editor, folder):
    """Milliseconds from Ctrl-E until the next line is on the screen, in 1 MB of TypeScript."""
    session = open_file(editor, folder, "code.ts", "export class", wait=1)
    times = [press(session, "\x05", lambda screen, top=top: first_number(screen) == top + 1) for top in range(1, STEPS + 1)]
    measure.quit_without_saving(editor, session)
    return times


def keys_with_problems(editor, folder):
    """Milliseconds from a key to its letter while a language server tells the problems of thousands of files."""
    session = open_file(editor, folder, "main.go", "value_3 ", variables={"PATH": f"{folder / 'busy/bin'}{os.pathsep}{os.environ['PATH']}"})
    return type_and_quit(editor, session, pause=0.005)


def keys_with_changes(editor, folder):
    """Milliseconds from a key to its letter in a file with 2,000 changes since the last commit."""
    session = open_file(editor, folder, "changed.txt", "┇")
    return type_and_quit(editor, session)


def keys_beside_a_program(editor, folder):
    """Milliseconds from a key to its letter while a program in another window writes as fast as it can."""
    session = open_file(editor, folder, "10_mb.txt", "some_name")
    session.type(":split\r:terminal yes abcdefgh\r")
    session.wait_for("TERMINAL")
    # To Normal mode there, and to the window below.
    session.type("\x1c\x0e")
    session.wait_for("NORMAL")
    session.type("\x17j")
    times = type_letters(editor, session)
    session.crash()
    return times


def next_matches(editor, folder):
    """Milliseconds from `n` until the cursor is at the next match, with one in every line of 1 MB."""
    session = Session(editor.program, ["1_mb.txt"], folder, rows=50, columns=160)
    session.wait_for("some_name")
    session.type("/12345\r")
    session.wait_until(lambda screen: screen.row == 0 and screen.column > 30, "the first match")
    times = [press(session, "n", lambda screen, row=row: screen.row == row) for row in range(1, 41)]
    measure.quit_without_saving(editor, session)
    return times


def replace_all(editor, folder):
    """Milliseconds for `:%s` in 10 MB with a match in every line."""
    session = open_file(editor, folder, "10_mb.txt", "some_name", wait=0.5)
    session.type(":%s/some/any/")
    session.wait_for(":%s/some/any/")
    times = [press(session, "\r", lambda screen: "Replaced" in screen.text())]
    measure.quit_without_saving(editor, session)
    return times


def open_file(editor, folder, name, text, wait=0.0, variables={}):
    """Waits until `text` is on the screen, and then some seconds more, for what comes without a sign on the screen."""
    session = Session(editor.program, [name], folder / "busy", rows=50, columns=160, variables=variables)
    session.wait_for(text)
    time.sleep(wait)
    return session


def type_and_quit(editor, session, pause=0.0):
    times = type_letters(editor, session, pause)
    measure.quit_without_saving(editor, session)
    return times


def type_letters(editor, session, pause=0.0):
    """Types into new lines, high enough that nothing scrolls, and waits for each letter."""
    session.type("10Go")
    session.wait_for(editor.insert_mode)
    times = []
    typed = ""
    for i in range(KEYS):
        if i % 50 == 49:
            row = session.screen.row + 1
            session.type("\r")
            session.wait_until(lambda screen: screen.row == row, "a new line")
            typed = ""
        typed += "abcdefg"[i % 7]
        times.append(press(session, typed[-1], lambda screen: typed in screen.lines()[screen.row]))
        time.sleep(pause)
    return times


def press(session, key, is_done):
    """Milliseconds from a key until `is_done(screen)`, which must not be true before."""
    session.read_what_is_there()
    assert not is_done(session.screen), f"What {key!r} should do was there before.\n{session.picture()}"
    before = time.perf_counter()
    session.type(key)
    session.wait_until(is_done, f"what {key!r} should do")
    return (session.drawn - before) * 1000


def first_number(screen):
    """The number of the first line on the screen."""
    return int(re.search(r"\d+", screen.lines()[0])[0])


def serve():
    """A language server that only tells problems, all at once as soon as a file is open. Twenty for each file."""
    while line := sys.stdin.buffer.readline():
        sys.stdin.buffer.readline()
        message = json.loads(sys.stdin.buffer.read(int(line.split(b":")[1])))
        if message["method"] == "initialize":
            send({"id": message["id"], "result": {"capabilities": {"textDocumentSync": 2}}})
        elif message["method"] == "textDocument/didOpen":
            for i in range(FILES_WITH_PROBLEMS):
                uri = Path(f"other_{i}.go").absolute().as_uri()
                send({"method": "textDocument/publishDiagnostics", "params": {"uri": uri, "diagnostics": [problem(n) for n in range(20)]}})
        elif "id" in message:
            send({"id": message["id"], "result": None})


def problem(line):
    places = {"start": {"line": line, "character": 0}, "end": {"line": line, "character": 3}}
    return {"range": places, "severity": 1, "message": "Something is wrong with this value."}


def send(message):
    data = json.dumps({"jsonrpc": "2.0", **message}).encode()
    sys.stdout.buffer.write(b"Content-Length: %d\r\n\r\n" % len(data) + data)
    sys.stdout.buffer.flush()


ROWS = [
    ("Scroll a line, 1 MB of TypeScript", scrolling),
    ("Key, problems of 8,000 files arrive", keys_with_problems),
    ("Key, 2,000 changes since the last commit", keys_with_changes),
    ("Key, a program writes without end", keys_beside_a_program),
    ("`n`, a match in every line of 1 MB", next_matches),
    ("`:%s`, a match in every line of 10 MB", replace_all),
]


def main():
    editors = [measure.iv(os.path.abspath(path)) for path in sys.argv[1:]]
    names = ["this iv", "the other"][: len(editors)]
    print(f"| Milliseconds, and those of the slowest | {' | '.join(names)} |")
    print(f"|:--|{'--:|' * len(names)}")
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        measure.prepare(folder, editors[:1])
        prepare(folder, editors[0])
        for what, sample in ROWS:
            samples = [[time for _ in range(ROUNDS) for time in sample(editor, folder)] for editor in editors]
            print(f"| {what} | {' | '.join(f'{statistics.median(times):.1f}, {max(times):.1f}' for times in samples)} |", flush=True)


if __name__ == "__main__":
    main()
