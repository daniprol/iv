"""The list of completions and the parameters of a call, with a language server that knows two names."""

import json
import os
import sys
import time

from session import Session

# iv starts the program with this name for a file in Go.
SERVER = """#!{python}
import sys
sys.path[:0] = {folders!r}
import completion
completion.serve()
"""

ABILITIES = {
    "positionEncoding": "utf-8", "textDocumentSync": 2,
    "completionProvider": {"triggerCharacters": ["."], "resolveProvider": True},
    "signatureHelpProvider": {"triggerCharacters": ["(", ","]},
}


def serve():
    """Answers questions until the other side closes."""
    while line := sys.stdin.buffer.readline():
        sys.stdin.buffer.readline()
        message = json.loads(sys.stdin.buffer.read(int(line.split(b":")[1])))
        if "id" not in message:
            continue
        answer = json.dumps({"jsonrpc": "2.0", "id": message["id"], "result": answer_to(**message)}).encode()
        sys.stdout.buffer.write(b"Content-Length: %d\r\n\r\n" % len(answer) + answer)
        sys.stdout.buffer.flush()


def answer_to(method, params=None, **_):
    start = {"line": 0, "character": 0}
    if method == "initialize":
        return {"capabilities": ABILITIES}
    if method == "textDocument/completion":
        return [{"label": "return", "kind": 14}, {"label": "response", "kind": 6}]
    if method == "completionItem/resolve":
        edit = {"range": {"start": start, "end": start}, "newText": "import http\n"}
        return {**params, "documentation": f"About {params['label']}.", "additionalTextEdits": [edit]}
    if method == "textDocument/signatureHelp":
        return {"signatures": [{"label": "send(a, b)", "parameters": [{"label": "a"}, {"label": "b"}]}]}
    return None


def start(iv, folder, **size):
    """Opens an empty file, and waits for the server."""
    program = folder / "bin" / "gopls"
    program.parent.mkdir()
    program.write_text(SERVER.format(python=sys.executable, folders=sys.path))
    program.chmod(0o755)
    os.environ["PATH"] = f"{program.parent}:{os.environ['PATH']}"
    (folder / "main.go").write_text("// a file\n")
    session = Session(iv, ["main.go"], folder, **size)
    session.wait_for("// a file")
    for _ in range(100):
        # The box shows how the server is at this moment.
        session.type(":servers\r")
        session.wait_for("server")
        is_ready = "gopls: ready" in session.screen.text()
        session.type("\x1b")
        session.wait_until(lambda screen: "server" not in screen.text(), "a text without a box or a message")
        if is_ready:
            return session
        time.sleep(0.05)
    raise AssertionError("The server did not get ready.")


def quit_without_saving(session):
    session.type("\x1b")
    session.type(":qa!\r")
    assert session.exit_code() == 0


def test_lists_names_explains_and_imports(iv, folder):
    session = start(iv, folder)
    session.type("ox = re")
    session.wait_for("│ return     keyword │")
    # The names stand below the word, which two columns for signs have moved.
    session.wait_until(lambda screen: screen.lines()[3].startswith("~   │ response"), "the list in the column of the word")
    session.type("\x0e")
    session.wait_for("About response.")
    session.type("\r")
    session.wait_for("x = response")
    session.wait_for("import http")
    session.type("\x1bu")
    session.wait_until(lambda screen: "response" not in screen.text() and "import" not in screen.text(), "the text from before")
    quit_without_saving(session)


def test_shows_parameters_above_the_line(iv, folder):
    session = start(iv, folder)
    session.type("o\r\rsend(")
    session.wait_until(lambda screen: "│ send(a, b) │" in screen.lines()[1], "the parameters")
    session.type("re")
    session.wait_for("return")
    session.wait_for("send(a, b)")
    session.type("\x1b")
    session.wait_until(lambda screen: "│" not in screen.text(), "no boxes")
    quit_without_saving(session)
