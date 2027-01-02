"""`iv ctl`: another program shows files and changes in an iv that is running, and hears what language servers say."""

import json
import os
import shutil
import signal
import socket
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

import language_servers
from session import Session


@contextmanager
def sockets():
    """A short folder for the sockets, because macOS allows only 104 characters, and its folders for tests are long."""
    folder = tempfile.mkdtemp(dir="/tmp")
    try:
        yield {"XDG_RUNTIME_DIR": folder}
    finally:
        shutil.rmtree(folder)


def start(iv, folder, arguments, variables):
    """An iv that listens already."""
    before = set(addresses(variables))
    session = Session(iv, arguments, folder, variables=variables)
    session.wait_for("NORMAL")
    end = time.monotonic() + 10
    while not set(addresses(variables)) - before:
        assert time.monotonic() < end, "iv doesn't listen."
        time.sleep(0.005)
    return session


def addresses(variables):
    return list(Path(variables["XDG_RUNTIME_DIR"]).glob("iv/*.sock"))


def begin(iv, folder, variables, *arguments):
    environment = {"PATH": os.environ["PATH"], "HOME": str(folder), **variables}
    return subprocess.Popen(
        [iv, "ctl", *arguments], cwd=folder, env=environment,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )


def ctl(iv, folder, variables, *arguments, text=""):
    """The exit code, what it has written, and its errors."""
    process = begin(iv, folder, variables, *arguments)
    output, errors = process.communicate(text, timeout=20)
    return process.returncode, output, errors


def write_files(folder):
    (folder / "a.txt").write_text("one\ntwo\nthree\n")
    (folder / "b.txt").write_text("first\nsecond\nthird\n")


def test_opens_a_file_at_its_line(iv, folder):
    write_files(folder)
    with sockets() as variables:
        session = start(iv, folder, ["a.txt"], variables)
        assert ctl(iv, folder, variables, "open", "b.txt:2:3") == (0, "", "")
        session.wait_for("second")
        session.type("x:wq\r")
        assert session.exit_code() == 0
        assert (folder / "b.txt").read_text() == "first\nseond\nthird\n"
        assert addresses(variables) == [], "The socket stays."


def test_never_takes_the_keyboard(iv, folder):
    """Somebody is typing. The file appears beside, and the next letters are still for the old one."""
    write_files(folder)
    with sockets() as variables:
        session = start(iv, folder, ["a.txt"], variables)
        session.type("iab")
        session.wait_for("abone")
        assert ctl(iv, folder, variables, "open", "b.txt")[0] == 0
        session.wait_for("second")
        session.type("cd\x1b:wa\r")
        session.wait_for("Saved")
        session.type(":qa\r")
        assert session.exit_code() == 0
        assert (folder / "a.txt").read_text().startswith("abcdone\n")
        assert (folder / "b.txt").read_text().startswith("first\n")


def test_a_person_decides_about_each_change(iv, folder):
    write_files(folder)
    with sockets() as variables:
        session = start(iv, folder, ["b.txt"], variables)
        asking = begin(iv, folder, variables, "diff", "--from", "claude", "a.txt")
        asking.stdin.write("ONE\ntwo\nTHREE\n")
        asking.stdin.close()
        session.wait_for("claude wants to change a.txt")
        session.wait_for("+ THREE")
        assert (folder / "a.txt").read_text() == "one\ntwo\nthree\n"
        session.type(":proposal\ry")
        session.wait_for("Taken. 1 left.")
        session.type("n")
        assert asking.wait(timeout=10) == 0
        assert asking.stdout.read() == "1 change taken, 1 refused. a.txt is saved. Read it again.\n"
        assert (folder / "a.txt").read_text() == "ONE\ntwo\nthree\n"
        session.type(":qa\r")
        assert session.exit_code() == 0


def test_says_when_all_changes_are_refused(iv, folder):
    write_files(folder)
    with sockets() as variables:
        session = start(iv, folder, ["a.txt"], variables)
        (folder / "new.txt").write_text("other\n")
        asking = begin(iv, folder, variables, "diff", "a.txt", "new.txt")
        session.wait_for("A program wants to change")
        session.type(":proposal\rN")
        output, _ = asking.communicate(timeout=10)
        assert (asking.returncode, output) == (3, "The change is refused. a.txt is as it was.\n")
        # The same text is no question.
        assert ctl(iv, folder, variables, "diff", "a.txt", "a.txt")[:2] == (0, "a.txt has this text already.\n")
        session.type(":q\r")
        assert session.exit_code() == 0


def test_makes_a_new_file(iv, folder):
    """Also in a folder that doesn't exist yet."""
    with sockets() as variables:
        session = start(iv, folder, [], variables)
        asking = begin(iv, folder, variables, "diff", "src/new.txt")
        asking.stdin.write("hello\n")
        asking.stdin.close()
        session.wait_for("+ hello")
        session.type(":proposal\rY")
        assert asking.wait(timeout=10) == 0
        assert (folder / "src" / "new.txt").read_text() == "hello\n"
        session.type(":qa\r")
        assert session.exit_code() == 0


def test_a_program_that_ends_takes_its_question_back(iv, folder):
    write_files(folder)
    with sockets() as variables:
        session = start(iv, folder, ["a.txt"], variables)
        asking = begin(iv, folder, variables, "diff", "a.txt", "b.txt")
        session.wait_for("+ second")
        asking.send_signal(signal.SIGINT)
        asking.wait(timeout=10)
        session.wait_until(lambda screen: "+ second" not in screen.text(), "the end of the list")
        # And the other way around: iv ends while a program waits.
        asking = begin(iv, folder, variables, "diff", "a.txt", "b.txt")
        session.wait_for("+ second")
        session.type(":qa\r")
        assert session.exit_code() == 0
        _, errors = asking.communicate(timeout=10)
        assert asking.returncode == 1 and errors.endswith("iv has ended.\n")


def test_reports_what_language_servers_find(iv, folder):
    """Also in a file that isn't open, and after another program has changed it. `a.txt` is for the session to start with."""
    write_files(folder)
    with sockets() as variables:
        language_servers.install_server(folder)
        session = start(iv, folder, ["a.txt"], {**variables, "PATH": f"{folder / 'bin'}:{os.environ['PATH']}"})
        expected = "main.go:2:1: error: This is bad.\n    Really. [fake]\n"
        assert ctl(iv, folder, variables, "diagnostics", "main.go") == (0, expected, "")
        session.type(":e main.go\r")
        session.wait_for("bad")
        (folder / "main.go").write_text("good\n")
        assert ctl(iv, folder, variables, "diagnostics", "main.go") == (0, "", "No problems, says gopls.\n")
        (folder / "main.go").write_text("good\nso\n\nbad\n")
        code, output, _ = ctl(iv, folder, variables, "diagnostics", "--json", "main.go")
        found = json.loads(output)
        assert code == 0 and found["not_ready"] == [] and found["checked_by"] == ["gopls"]
        (problem,) = found["problems"]
        assert (problem["line"], problem["column"], problem["end_column"]) == (4, 1, 4)
        assert Path(problem["path"]).name == "main.go" and problem["severity"] == "error"
        # Without a file, it is about everything that is open. No server knows text files.
        assert ctl(iv, folder, variables, "diagnostics")[1] == "main.go:4:1: error: This is bad.\n    Really. [fake]\n"
        assert ctl(iv, folder, variables, "diagnostics", "a.txt") == (0, "", "iv has no language server for a.txt.\n")
        session.type(":qa\r")
        assert session.exit_code() == 0


def test_finds_the_right_iv(iv, folder):
    """The one that works around the file, even if somebody has used the other one later. In a terminal of iv, that one."""
    here, there = folder / "here", folder / "there"
    for place in (here, there):
        place.mkdir()
        write_files(place)
    with sockets() as variables:
        first = start(iv, here, [], variables)
        second = start(iv, there, [], variables)
        assert ctl(iv, folder, variables, "open", "here/b.txt")[0] == 0
        first.wait_for("second")
        second.type(":terminal " + f"'{iv}' ctl open '{here / 'a.txt'}'; echo d''one\r")
        second.wait_for("three")
        second.wait_for("done")
        for session in (first, second):
            session.type("\x1c\x0e:qa!\r")
            assert session.exit_code() == 0
        assert ctl(iv, folder, variables, "open", "here/b.txt")[::2] == (
            1, "No iv is running that could do this. Start one, and try again.\n")


def test_an_iv_that_is_stopped_or_has_crashed_holds_nobody_up(iv, folder):
    write_files(folder)
    with sockets() as variables:
        crashed = start(iv, folder, ["a.txt"], variables)
        crashed.crash()
        stopped = start(iv, folder, ["a.txt"], variables)
        assert len(addresses(variables)) == 1, "The socket of a crashed iv stays."
        stopped.signal(signal.SIGSTOP)
        began = time.monotonic()
        code, _, errors = ctl(iv, folder, variables, "open", "b.txt")
        assert code == 1 and errors.endswith("fg brings it back.\n")
        assert time.monotonic() - began < 5
        works = start(iv, folder, [], variables)
        assert ctl(iv, folder, variables, "open", "b.txt")[0] == 0
        works.wait_for("second")
        stopped.signal(signal.SIGCONT)
        for session in (works, stopped):
            session.type(":qa!\r")
            assert session.exit_code() == 0


def test_only_this_user_can_connect(iv, folder):
    """What others could do isn't tested, because the tests run as one user."""
    with sockets() as variables:
        session = start(iv, folder, [], variables)
        (address,) = addresses(variables)
        assert address.stat().st_mode & 0o777 == 0o600
        assert address.parent.stat().st_mode & 0o777 == 0o700
        session.type(":q\r")
        assert session.exit_code() == 0


def test_answers_what_it_does_not_understand(iv, folder):
    """Any program can speak the format, one message in each line."""
    with sockets() as variables:
        session = start(iv, folder, [], variables)
        (address,) = addresses(variables)
        with socket.socket(socket.AF_UNIX) as line:
            line.settimeout(10)
            line.connect(str(address))
            # A question in two parts, one that no iv knows, and something that is no message.
            line.sendall(b'{"jsonrpc":"2.0","id":"a","meth')
            time.sleep(0.05)
            line.sendall(b'od":"hello"}\nnonsense\n{"jsonrpc":"2.0","id":2,"method":"run","params":{"line":"!rm"}}\n')
            answers = line.makefile("rb")
            refusal, hello = sorted((json.loads(answers.readline()) for _ in range(2)), key=lambda answer: str(answer["id"]))
        assert refusal["id"] == 2 and refusal["error"]["code"] == -32601
        assert hello["id"] == "a" and hello["result"]["protocol"] == 1 and hello["result"]["folder"] == str(folder.resolve())
        session.type(":q\r")
        assert session.exit_code() == 0


def test_wrong_arguments_say_what_is_right(iv, folder):
    with sockets() as variables:
        assert ctl(iv, folder, variables, "--help")[0] == 0
        for arguments, words in [
            ([], "open, diff, diagnostics or notes"), (["run"], "doesn't know run"), (["open"], "needs the names"), (["diff", "a", "b", "c"], "new version"),
        ]:
            code, output, errors = ctl(iv, folder, variables, *arguments)
            assert code == 2 and output == "" and words in errors, errors
        assert ctl(iv, folder, variables, "open", ".")[::2] == (1, ". is a folder, and iv ctl only opens files.\n")
        assert ctl(iv, folder, variables, "diagnostics", "none.py")[::2] == (1, "There is no file none.py.\n")
