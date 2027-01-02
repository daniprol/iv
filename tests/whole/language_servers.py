"""Language servers as people meet them: one that works, one that hangs, and one that crashes. The server is a small program of our
own, so this needs nothing installed. docs/plan.md says how to try real ones."""

import itertools
import json
import os
import sys
import time
from pathlib import Path

from files import wait_until
from scripts import write_settings
from session import Session
from terminals import make_program

TEXT = "one two\nbad\none\n"


def serve(way):
    """Knows one name, `one`, and doesn't like `bad`. `way` is how it behaves after the start."""
    texts = {}
    while line := sys.stdin.buffer.readline():
        sys.stdin.buffer.readline()
        message = json.loads(sys.stdin.buffer.read(int(line.split(b":")[1])))
        method, params = message["method"], message.get("params")
        if method == "initialize":
            can = {"textDocumentSync": 1, "hoverProvider": True, "renameProvider": True, "definitionProvider": True, "documentFormattingProvider": True}
            moves = {"willRename": {"filters": [{"pattern": {"glob": "**/*.go"}}]}}
            can["workspace"] = {"fileOperations": moves}
            send({"id": message["id"], "result": {"capabilities": can}})
            if way == "hangs":
                time.sleep(60)
        elif method == "textDocument/didOpen":
            texts[params["textDocument"]["uri"]] = params["textDocument"]["text"]
            if way == "crashes":
                with open("opened.txt", "a") as opened:
                    opened.write("once\n")
            if way == "floods":
                flood()
            tell_problems(params["textDocument"])
        elif method == "textDocument/didChange":
            texts[params["textDocument"]["uri"]] = params["contentChanges"][0]["text"]
            tell_problems({"uri": params["textDocument"]["uri"], "text": params["contentChanges"][0]["text"]})
        elif method == "textDocument/hover":
            if way == "crashes":
                sys.exit("the server has a fault")
            send({"id": message["id"], "result": {"contents": "# one\nIt is **the** first number."}})
        elif method == "textDocument/definition":
            place = {"uri": Path("other.go").absolute().as_uri(), "range": part(1, 0, 3)}
            send({"id": message["id"], "result": place})
        elif method == "textDocument/rename":
            edits = [{"range": part(0, 0, 3), "newText": params["newName"]}, {"range": part(2, 0, 3), "newText": params["newName"]}]
            other = [{"range": part(1, 0, 3), "newText": params["newName"]}]
            changes = {params["textDocument"]["uri"]: edits, Path("other.go").absolute().as_uri(): other}
            send({"id": message["id"], "result": {"changes": changes}})
        elif method == "textDocument/formatting":
            # As many servers do it: slowly, and with a whole new text, although only blanks are different.
            time.sleep(0.3)
            lines = texts[params["textDocument"]["uri"]].split("\n")
            whole = {"start": {"line": 0, "character": 0}, "end": {"line": len(lines), "character": 0}}
            tidy = "\n".join(" ".join(line.split()) for line in lines)
            send({"id": message["id"], "result": [{"range": whole, "newText": tidy}]})
        elif method == "workspace/willRenameFiles":
            new_name = Path(params["files"][0]["newUri"]).stem
            edits = [{"range": part(0, 0, 3), "newText": new_name}]
            send({"id": message["id"], "result": {"changes": {Path("main.go").absolute().as_uri(): edits}}})
        elif "id" in message:
            send({"id": message["id"], "result": None})


def send(message):
    data = json.dumps({"jsonrpc": "2.0", **message}).encode()
    sys.stdout.buffer.write(b"Content-Length: %d\r\n\r\n" % len(data) + data)
    sys.stdout.buffer.flush()


def part(line, start, end):
    return {"start": {"line": line, "character": start}, "end": {"line": line, "character": end}}


def tell_problems(document):
    problems = [
        {"range": part(number, 0, 3), "severity": 1, "message": "This is bad.\nReally.", "source": "fake"}
        for number, line in enumerate(document["text"].split("\n")) if line.startswith("bad")
    ]
    send({"method": "textDocument/publishDiagnostics", "params": {"uri": document["uri"], "diagnostics": problems}})


def flood():
    """Tells problems of more and more files, until nobody listens. The text is ready before, so that this is faster than iv."""
    problems = [{"range": part(line, 0, 3), "severity": 1, "message": "This is bad.", "source": "fake"} for line in range(20)]
    uri = Path("0000000.go").absolute().as_uri()
    data = json.dumps({"jsonrpc": "2.0", "method": "textDocument/publishDiagnostics", "params": {"uri": uri, "diagnostics": problems}})
    message = f"Content-Length: {len(data)}\r\n\r\n{data}"
    for i in itertools.count():
        sys.stdout.buffer.write(message.replace("0000000.go", f"{i:07}.go").encode())


def start(iv, folder, way="works", name="gopls", file="main.go"):
    """Opens a file for which our server is responsible."""
    install_server(folder, way, name, file)
    return open_file(iv, folder, file)


def install_server(folder, way="works", name="gopls", file="main.go"):
    """Writes a project, and our server. Its program has the name that iv knows for such a file."""
    make_program(
        folder / "bin" / name, f"import sys\nsys.path[:0] = {sys.path!r}\nimport language_servers\nlanguage_servers.serve({way!r})\n"
    )
    (folder / "go.mod").write_text("module fake\n")
    (folder / file).write_text(TEXT)
    (folder / "other.go").write_text("first\none\n")


def open_file(iv, folder, file, has_wavy_lines=False):
    path = os.environ["PATH"]
    os.environ["PATH"] = f"{folder / 'bin'}{os.pathsep}{path}"
    try:
        session = Session(iv, [file], folder)
    finally:
        os.environ["PATH"] = path
    session.screen.has_wavy_lines = has_wavy_lines
    session.wait_for("one two")
    return session


def quit_without_saving(session):
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_shows_problems_and_repairs(iv, folder):
    session = start(iv, folder)
    session.wait_for("1 error")
    session.type("]d")
    session.wait_for("Really.")
    session.type("\x1b")
    # All of it opens when the cursor has rested.
    session.wait_until(lambda screen: "✗ This is bad." in screen.lines()[1] and "Really." in screen.lines()[2], "the message beside the code")
    # While the cursor is elsewhere, the line says less.
    session.type("gg")
    session.wait_until(lambda screen: "✗ This is bad." in screen.lines()[1] and "Really" not in screen.text(), "the short message")
    # Nothing is wrong any more.
    session.type("jxxx")
    session.wait_until(lambda screen: "error" not in screen.text() and "✗" not in screen.text(), "no problems")
    quit_without_saving(session)


def test_draws_a_wave_where_the_terminal_says_that_it_can(iv, folder):
    """Nobody knows the name of our test terminal. So iv has to ask it, and without an answer, the line is straight."""
    install_server(folder)
    for has_wavy_lines in [True, False]:
        session = open_file(iv, folder, "main.go", has_wavy_lines)
        session.wait_for("1 error")
        # Without a theme, the line is red, which has the number 1. Without a wave, the letters are as red as the `E` before them.
        code = b"4:3;58:5:1mbad" if has_wavy_lines else b"31mE \x1b[4mbad"
        session.wait_until(lambda _: code in session.last_output, "the line under the mistake")
        quit_without_saving(session)


def test_the_mouse_goes_to_a_definition(iv, folder):
    """With Ctrl and a click, and with the menu of the right button."""
    ctrl, right = 16, 2
    session = start(iv, folder)
    session.wait_for("1 error")
    session.type(f"G\x1b[<{ctrl};1;3M\x1b[<{ctrl};1;3m")
    session.wait_for("other.go")
    session.type("\x0f")
    session.wait_for("one two")
    session.type(f"\x1b[<{right};1;3M")
    session.wait_for("Go to definition       gd")
    session.type("j\r")
    session.wait_for("other.go")
    quit_without_saving(session)


def test_stays_usable_beside_a_server_that_never_stops(iv, folder):
    """It once took in one message after the other, and never drew again."""
    session = start(iv, folder, "floods")
    # So many files that looking through all of them for each message would be too slow.
    opened = time.monotonic()
    session.wait_until(lambda _: time.monotonic() - opened > 1, "a second")
    session.type("Ostill here")
    session.wait_for("still here", seconds=5)
    session.type("\x1b")
    session.wait_for("NORMAL")
    quit_without_saving(session)


def test_explains_goes_and_comes_back(iv, folder):
    session = start(iv, folder)
    session.wait_for("1 error")
    session.type("K")
    session.wait_for("It is the first number.")
    session.type("gd")
    session.wait_until(lambda screen: "first" in screen.lines()[0] and "other.go" in screen.text(), "the other file")
    session.type("\x0f")
    session.wait_for("one two")
    quit_without_saving(session)


def rename(iv, folder):
    """Renames `one` in both files, and waits until iv shows all places."""
    session = start(iv, folder)
    session.wait_for("1 error")
    session.type("grn")
    session.wait_for(":rename one")
    session.type("s\r")
    session.wait_for("Rename to ones  3 changes in 2 files")
    for line in ["- one two", "- one\n", "other.go [+]", "Nothing is saved yet."]:
        assert line in session.screen.text(), line
    assert (folder / "other.go").read_text() == "first\none\n"
    return session


def test_keeps_a_rename_in_two_files(iv, folder):
    session = rename(iv, folder)
    session.type(":wq\r")
    session.wait_until(lambda screen: (folder / "other.go").read_text() == "first\nones\n", "the saved file")
    session.wait_until(lambda screen: (folder / "main.go").read_text() == "ones two\nbad\nones\n", "the other saved file")
    session.wait_until(lambda screen: "other.go" not in screen.text() and "main.go" in screen.text(), "the file from before")
    quit_without_saving(session)


def test_leaves_a_rename_in_two_files(iv, folder):
    session = rename(iv, folder)
    session.type("do")
    session.wait_for("2 changes in 2 files")
    session.type(":q!\r")
    session.wait_until(lambda screen: "other.go" not in screen.text() and "one two" in screen.text(), "the file from before")
    # Nothing is left to save.
    session.type(":qa\r")
    assert session.exit_code() == 0
    assert (folder / "main.go").read_text() == TEXT and (folder / "other.go").read_text() == "first\none\n"


def test_makes_every_text_tidy_before_it_is_saved(iv, folder):
    """Also one that nobody sees, and the cursor stays in its word."""
    write_settings(folder, """
        iv.on("before_save", function(event)
          if event.path:match("%.go$") then iv.cmd("format") end
        end)
    """)
    session = start(iv, folder)
    session.wait_for("1 error")
    session.type("A   three\x1b:e other.go\r")
    session.wait_for("first")
    session.type("A   second   third\x1bbix\x1b:wa\r")
    session.wait_until(lambda screen: (folder / "main.go").read_text() == "one two three\nbad\none\n", "the tidy file that nobody sees")
    session.wait_until(lambda screen: (folder / "other.go").read_text() == "first second xthird\none\n", "the tidy file")
    session.wait_for("1:14")
    # One step takes back what the server has done, and the next one what somebody has typed.
    session.type("u")
    session.wait_for("first   second   xthird")
    session.type("u")
    session.wait_for("first   second   third")
    session.type(":wqa\r")
    assert session.exit_code() == 0
    assert (folder / "other.go").read_text() == "first second third\none\n"


def test_changes_what_mentions_a_renamed_file(iv, folder):
    session = start(iv, folder)
    session.wait_for("1 error")
    session.type("\x0e")
    session.wait_for("other.go")
    session.type("jr" + "\x15third\r")
    session.wait_for("Renamed 1 file. Changed 1 place.")
    assert (folder / "third.go").exists() and not (folder / "other.go").exists()
    session.type("q:wa\r")
    session.wait_until(lambda screen: (folder / "main.go").read_text() == "third two\nbad\none\n", "the saved file")
    quit_without_saving(session)


def test_nobody_notices_a_server_that_hangs(iv, folder):
    session = start(iv, folder, "hangs")
    # With each line the server gets the whole text, which is soon more than fits in the pipe to it. It reads nothing any more.
    # We read after each line, as a terminal does. Otherwise iv waits for us on macOS, while we wait for iv.
    for number in range(40):
        session.type(f"oline {number} {'x' * 200}\x1b")
        session.wait_for(f"line {number} x", 1)
    session.type("K")
    session.type("ggO")
    for number in range(20):
        session.type("z")
        session.wait_for("z" * (number + 1), 1)
    session.type("\x1b")
    started = time.perf_counter()
    quit_without_saving(session)
    assert time.perf_counter() - started < 1


def test_starts_a_server_again_after_a_crash(iv, folder):
    session = start(iv, folder, "crashes")
    session.wait_for("1 error")
    for starts in [1, 2, 3, 4]:
        # Each new one has to know the text first, and it finds the same problem. The one before is still on the screen for a moment.
        wait_until(lambda: (folder / "opened.txt").read_text().count("once") == starts)
        session.wait_for("1 error")
        session.type("K")
        session.wait_for("gopls has stopped.")
        session.type("\x1b")
        session.wait_until(lambda screen: "stopped" not in screen.text(), "no message")
    session.type(":servers\r")
    session.wait_for("has stopped. the server has a fault")
    session.type("\x1b")
    quit_without_saving(session)


def test_asks_before_a_server_runs_code_of_a_project(iv, folder):
    (folder / "Cargo.toml").write_text("")
    session = start(iv, folder, name="rust-analyzer", file="main.rs")
    session.wait_for("rust-analyzer can run code of this project.")
    session.type("K")
    session.wait_for("rust-analyzer waits until you trust this project with :trust.")
    assert "1 error" not in session.screen.text()
    session.type(":trust\r")
    session.wait_for("1 error")
    quit_without_saving(session)
    # The next time it starts at once.
    session = open_file(iv, folder, "main.rs")
    session.wait_for("1 error")
    assert "trust" not in session.screen.text()
    quit_without_saving(session)
