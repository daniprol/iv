"""Counts how often a program loses what somebody types right after it gets a new size."""
import os, shutil, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[2] / "tools"))
from session import Session

LEAVE = "\x1c\x0e"
ROUNDS = 25
SH = shutil.which("sh")
READER = "import sys\nprint('ready', flush=True)\nfor line in sys.stdin:\n    print('got <' + line.strip() + '>', flush=True)\n"


def seen(session, text):
    end = time.perf_counter() + 2
    while time.perf_counter() < end:
        session.read_what_is_there()
        if text in session.screen.text():
            return True
        time.sleep(0.01)
    return False


def count(name, start, resize, way, back=lambda session, i: None, command="echo d''one{}", answer="done{}"):
    lost = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        session = start(Path(folder))
        for i in range(100, 100 + ROUNDS):
            resize(session, i)
            if way == "wait":
                time.sleep(0.5)
            if way == "enter":
                session.type("\r")
                time.sleep(0.2)
            session.type(command.format(i) + "\r")
            if not seen(session, answer.format(i)):
                lost.append(next((line for line in reversed(session.screen.lines()[:-2]) if str(i) in line), "nothing"))
            back(session, i)
        session.signal(15)
    print(f"{name}, {way}: {len(lost)} of {ROUNDS} lost {lost[:4]}", flush=True)


def direct(program, arguments, ready):
    def start(folder):
        (folder / "reader.py").write_text(READER)
        session = Session(program, arguments, folder)
        session.wait_for(ready)
        return session
    return start


def inside(iv, shell, command, ready):
    def start(folder):
        (folder / "reader.py").write_text(READER)
        session = Session(iv, [], folder, variables={**os.environ, **({"SHELL": shell} if shell else {"SHELL": ""})})
        session.wait_for("NORMAL")
        session.type(f":terminal {command}\r")
        session.wait_until(lambda screen: ready in "\n".join(screen.lines()[:-2]), "the program", 20)
        return session
    return start


def split(session, i):
    session.type(LEAVE + ":vsplit\ri")

def close(session, i):
    session.type(LEAVE + ":close\ri")
    time.sleep(0.3)

def resize(session, i):
    session.resize(24, 100 if i % 2 else 70)

iv = os.path.abspath(sys.argv[1])
python = sys.executable.replace("\\", "/")
for way in ["at once", "wait", "enter"]:
    count("Git's shell without iv", direct(SH, [], "$"), resize, way)
    count("Git's shell in iv", inside(iv, SH, "", "$"), split, way, close)
    count("Python without iv", direct(sys.executable, ["reader.py"], "ready"), resize, way, command="word{}", answer="<word{}>")
    count("Python in iv", inside(iv, None, f"& '{python}' reader.py", "ready"), split, way, close, command="word{}", answer="<word{}>")
