"""Looks at the window of iv as a screen reader on a Mac does: through the system's interface for accessibility.

    python3 tests/desktop/try_screen_reader.py ~/Applications/iv.app/Contents/MacOS/iv-window

Takes the keyboard for half a minute, so don't type meanwhile. The program that runs this needs the right to control the computer:
System Settings, Privacy & Security, Accessibility.
"""

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# The elements of the window, from the front to the back of the list, each with what a screen reader asks for.
READ = """function run([process]) {
    const program = Application("System Events").processes.whose({ unixId: Number(process) })[0];
    const names = ["AXRole", "AXDescription", "AXValue", "AXFocused", "AXSelected", "AXSelectedTextRange"];
    const found = [];
    const add = element => {
        const values = {};
        for (const attribute of element.attributes()) {
            if (names.includes(attribute.name())) values[attribute.name()] = attribute.value();
        }
        found.push(values);
        element.uiElements().forEach(add);
    };
    add(program.windows[0]);
    return JSON.stringify(found);
}"""


def system_events(command):
    subprocess.run(["osascript", "-e", f'tell application "System Events" to {command}'], check=True, capture_output=True)


class Window:
    def __init__(self, process):
        self.process = process

    def elements(self):
        command = ["osascript", "-l", "JavaScript", "-e", READ, str(self.process.pid)]
        answer = subprocess.run(command, capture_output=True, text=True)
        return json.loads(answer.stdout) if answer.returncode == 0 else []

    def wait_for(self, what, is_right):
        """Waits up to 20 seconds until `is_right` is true for one of the elements."""
        elements = []
        for _ in range(40):
            elements = self.elements()
            if any(is_right(element) for element in elements):
                print(f"The screen reader sees {what}.", flush=True)
                return
            time.sleep(0.5)
        sys.exit(f"The screen reader doesn't see {what}, but only:\n" + "\n".join(map(str, elements)))


def is_field(name):
    """A text field that gets the keys."""
    return lambda element: element.get("AXRole") == "AXTextField" and element.get("AXDescription") == name and element.get("AXFocused")


def is_text(text):
    return lambda element: element.get("AXRole") == "AXStaticText" and element.get("AXValue") == text


def is_chosen(name):
    return lambda element: element.get("AXRole") == "AXRow" and element.get("AXDescription") == name and element.get("AXSelected")


def main():
    program = os.path.abspath(sys.argv[1])
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "notes.txt").write_text("one\ntwo\n")
        process = subprocess.Popen([program, "notes.txt"], cwd=folder, env={**os.environ, "XDG_CONFIG_HOME": folder})
        try:
            window = Window(process)
            window.wait_for("the file", is_field("notes.txt"))
            window.wait_for("the second line", is_text("two"))
            system_events(f"set frontmost of (first process whose unix id is {process.pid}) to true")
            time.sleep(1)
            system_events('keystroke "jihello "')
            window.wait_for("what was typed", is_text("hello two"))
            window.wait_for("that it isn't saved", is_field("notes.txt, not saved"))
            system_events("key code 53")
            system_events('keystroke ":echo"')
            window.wait_for("the command line", is_field("command line"))
            window.wait_for("the command", is_text("echo"))
            system_events("key code 53")
            system_events('keystroke "p" using control down')
            window.wait_for("the picker", is_field("Files"))
            window.wait_for("the chosen file", is_chosen("notes.txt"))
        finally:
            process.kill()


main()
