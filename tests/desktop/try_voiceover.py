"""Edits, saves and uses the picker in the window of iv with VoiceOver, and checks what VoiceOver says.

    python3 tests/desktop/try_voiceover.py target/iv-window

Only for a machine that nobody uses: it switches VoiceOver on, and scripts have to be allowed to read what it says. On one of GitHub's
Macs, `npx @guidepup/setup setup --ci` allows that. See .github/workflows/voiceover.yml.
"""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

# What Cmd-F5 calls.
SWITCH_ON = """ObjC.bindFunction("dlopen", ["void *", ["char *", "int"]]);
$.dlopen("/usr/lib/libScreenReader.dylib", 1);
ObjC.bindFunction("_ScreenReaderStart", ["void", ["int"]]);
$._ScreenReaderStart(0);"""

# VoiceOver only knows its last phrase. This asks again and again, and writes down each new one.
LISTEN = """const reader = Application("VoiceOver");
let before = null;
while (true) {
    try {
        const phrase = reader.lastPhrase.content();
        if (phrase !== before) console.log(JSON.stringify(phrase));
        before = phrase;
    } catch (error) { delay(0.5); }
    delay(0.01);
}"""

CODES = {"<Esc>": 53, "<Enter>": 36, "<Down>": 125, "<BS>": 51}

# What somebody types, and what they hear.
STORY = [
    ("j", "port = 8080"),
    ("j", "empty line"),
    ("j", "some (more) words"),
    ("w", "left paren"),
    ("l", "m"),
    ("x", "deleted m"),
    ("u", "m"),
    ("i", "insert mode"),
    ("h", "h"),
    (".", "dot"),
    # Nobody can tell a phrase from the same one before it.
    ("<BS>", None),
    ("<BS>", "h"),
    ("<Esc>", "normal mode"),
    ("dd", "1 fewer line, last line"),
    ("V", "visual line mode"),
    ("k", "empty line, selected"),
    ("<Esc>", "normal mode"),
    (":", "command line"),
    ("w", "w"),
    ("<Enter>", "Saved notes.txt."),
    ("/", "search"),
    ("p", "p, port = 8080"),
    ("<Enter>", "The search went on from the start of the text. line 2, port = 8080, 1 of 1"),
    ("<Ctrl-P>", "Files, notes.txt, 1 of 2"),
    ("<Down>", "other.txt, 2 of 2"),
    ("<Enter>", "other.txt, line 1, something else"),
]


def osascript(*arguments):
    return subprocess.run(["osascript", *arguments], capture_output=True, text=True)


def press(keys):
    if keys in CODES:
        command = f"key code {CODES[keys]}"
    elif keys == "<Ctrl-P>":
        command = 'keystroke "p" using control down'
    else:
        command = f'keystroke "{keys}"'
    osascript("-e", f'tell application "System Events" to {command}')


class Listener:
    def __init__(self):
        self.process = subprocess.Popen(["osascript", "-l", "JavaScript", "-e", LISTEN], stderr=subprocess.PIPE, text=True)
        self.phrases = []
        threading.Thread(target=self.listen, daemon=True).start()

    def listen(self):
        for line in self.process.stderr:
            if line.startswith('"'):
                self.phrases.append(json.loads(line))
                print(f"{time.strftime('%X')}   {line.strip()}", flush=True)

    def wait_for(self, is_right, seconds, since=0):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if any(is_right(phrase) for phrase in self.phrases[since:]):
                return True
            time.sleep(0.05)
        return False


def main():
    program = os.path.abspath(sys.argv[1])
    osascript("-l", "JavaScript", "-e", SWITCH_ON)
    listener = Listener()
    if not listener.wait_for(lambda phrase: True, 60):
        sys.exit("VoiceOver says nothing.")
    missing = []
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "notes.txt").write_text("The first line\nport = 8080\n\nsome (more) words\nlast line\n")
        Path(folder, "other.txt").write_text("something else\n")
        window = subprocess.Popen([program, "notes.txt"], env={**os.environ, "XDG_CONFIG_HOME": folder}, cwd=folder)
        try:
            listener.wait_for(lambda phrase: "notes.txt" in phrase, 20)
            osascript("-e", f'tell application "System Events" to set frontmost of (first process whose unix id is {window.pid}) to true')
            # After ten seconds, VoiceOver explains once what a text field is, in the middle of whatever it says then.
            listener.wait_for(lambda phrase: "currently on a text field" in phrase, 15)
            time.sleep(1)
            for keys, phrase in STORY:
                heard = len(listener.phrases)
                print(f"{time.strftime('%X')} {keys}", flush=True)
                press(keys)
                if phrase and not listener.wait_for(phrase.__eq__, 5, since=heard):
                    missing.append(f"After {keys}, VoiceOver didn't say {phrase!r}.")
                # VoiceOver adds what it says by itself up to a second later, and it may be wrong.
                time.sleep(1)
        finally:
            window.kill()
            listener.process.kill()
    if missing:
        sys.exit("\n".join(missing))
    print("VoiceOver says what the keys do.")


main()
