"""Measures the editor Zed, for docs/speed.md. Zed has a window and no terminal version, so this looks at the pixels.

    python3 bench/zed.py zed.app/libexec/zed-editor

Zed runs in a virtual screen (Xvfb) that is also a file, so this can read the pixels while Zed draws them. Zed's
settings give the text of files a colour that nothing else on the screen has. "The text is there" means that pixels
of that colour are on the screen.

Only for Linux. Needs the packages xvfb, xdotool, libxtst6, mesa-vulkan-drivers, libvulkan1 and libasound2t64.
"""

import contextlib
import ctypes
import json
import mmap
import os
import random
import re
import signal
import statistics
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

STARTS = 20
STARTS_HUGE = 5
KEYS = 300
LETTERS_PER_LINE = 50
LETTERS = "abcd"
SMALL_FILE_LINES = 20
LINE = "let some_name = another_name + 12345\n"
PATIENCE = 60  # Seconds until we give up waiting for a picture.
PAUSE_BETWEEN_LOOKS = 0.0002  # Seconds. Without it, this script would take a processor core away from Zed.

SETTINGS = {
    # The colour that we look for. Zed follows the system's light or dark mode, so name one theme.
    "theme": "One Light",
    "theme_overrides": {"One Light": {"editor.foreground": "#ff00ff"}},
    # No network.
    "telemetry": {"diagnostics": False, "metrics": False},
    "auto_update": False,
    "auto_install_extensions": {"html": False},
    "disable_ai": True,
    # No questions, and every start is the same.
    "session": {"trust_all_worktrees": True, "restore_unsaved_buffers": False},
    "restore_on_startup": "none",
    # The cursor covers a few pixels of the text, so a cursor that blinks would look like a letter that changed.
    "cursor_blink": False,
}


class Screen:
    """A virtual screen whose pixels can be read from memory."""

    def __init__(self, folder):
        read_end, write_end = os.pipe()
        self.server = subprocess.Popen(
            ["Xvfb", "-screen", "0", "1280x800x24", "-fbdir", str(folder), "-displayfd", str(write_end)],
            pass_fds=[write_end],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        os.close(write_end)
        with os.fdopen(read_end) as pipe:
            self.name = ":" + pipe.readline().strip()
        with open(folder / "Xvfb_screen0", "rb") as file:
            self.memory = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
        # The file is in the old format XWD: a header of 4-byte numbers, a table of colours, then the pixels.
        header = struct.unpack(">25I", self.memory[:100])
        self.height, self.bytes_per_row = header[5], header[12]
        self.first_pixel = header[0] + header[19] * 12

    def text_pixels(self, top, height):
        """The pixels in some rows that have the colour of text, as a number with one byte for each pixel.

        0 means that there is no text. Two numbers are equal if the text looks the same.
        """
        start = self.first_pixel + top * self.bytes_per_row
        pixels = self.memory[start : start + height * self.bytes_per_row]  # Blue, green, red, unused.
        red = int.from_bytes(pixels[2::4].translate(IS_HIGH), "big")
        green = int.from_bytes(pixels[1::4].translate(IS_LOW), "big")
        blue = int.from_bytes(pixels[0::4].translate(IS_HIGH), "big")
        return red & green & blue

    def lines_of_text(self):
        """Where the lines of text are: a list of (first row, number of rows)."""
        lines = []
        for row in range(self.height):
            if self.text_pixels(row, 1) == 0:
                continue
            # A few empty rows are not the end of a line: there is space above an underscore and below the dot of an i.
            if lines and row - lines[-1][1] <= 4:
                lines[-1][1] = row
            else:
                lines.append([row, row])
        return [(first, last - first + 1) for first, last in lines]

    def close(self):
        self.server.terminate()
        self.server.wait()


IS_HIGH = bytes(1 if value > 200 else 0 for value in range(256))
IS_LOW = bytes(1 if value < 150 else 0 for value in range(256))


class Keyboard:
    """Presses keys through the X server's test extension, so Zed can't tell them from a real keyboard."""

    def __init__(self, screen):
        self.x11 = ctypes.CDLL("libX11.so.6")
        self.xtst = ctypes.CDLL("libXtst.so.6")
        self.x11.XOpenDisplay.restype = ctypes.c_void_p
        self.x11.XStringToKeysym.restype = ctypes.c_ulong
        self.display = ctypes.c_void_p(self.x11.XOpenDisplay(screen.name.encode()))

    def focus(self, screen):
        """Gives the window of Zed the keyboard. Normally a window manager does this, but there is none."""
        ids = subprocess.run(
            ["xdotool", "search", "--onlyvisible", "--class", "zed"],
            env={**os.environ, "DISPLAY": screen.name},
            capture_output=True,
            text=True,
        ).stdout.split()
        self.x11.XSetInputFocus(self.display, ctypes.c_ulong(int(ids[0])), 1, 0)
        self.x11.XSync(self.display, 0)

    def press(self, key, held=None):
        """Presses and releases a key. Returns the time just before."""
        codes = [self.code(name) for name in (held, key) if name]
        pressed = time.monotonic()
        for code in codes:
            self.xtst.XTestFakeKeyEvent(self.display, code, 1, 0)
        for code in reversed(codes):
            self.xtst.XTestFakeKeyEvent(self.display, code, 0, 0)
        self.x11.XFlush(self.display)
        return pressed

    def code(self, name):
        return self.x11.XKeysymToKeycode(self.display, ctypes.c_ulong(self.x11.XStringToKeysym(name.encode())))


class Zed:
    """One running Zed, with its own folders for settings and data."""

    def __init__(self, program, file, folder, screen):
        self.screen = screen
        self.log = b""
        # In a terminal, Zed writes its log there. So give it a terminal, as for a user who types `zed file`.
        self.terminal, terminal_of_zed = os.openpty()
        os.set_blocking(self.terminal, False)
        environment = {
            "PATH": "/usr/bin:/bin",
            "LANG": "C.UTF-8",
            "HOME": str(folder / "home"),
            "DISPLAY": screen.name,
            "ZED_ALLOW_EMULATED_GPU": "1",  # Otherwise a question covers the text when there is no graphics card.
        }
        if os.getuid() == 0:
            environment["ZED_ALLOW_ROOT"] = "true"
        command = [program, "--user-data-dir", str(folder / "data"), str(file)]
        self.started = time.monotonic()
        self.process = subprocess.Popen(
            command,
            env=environment,
            stdin=terminal_of_zed,
            stdout=terminal_of_zed,
            stderr=terminal_of_zed,
            start_new_session=True,
        )
        os.close(terminal_of_zed)

    def wait_until(self, condition, what):
        """Looks at the screen again and again until the condition holds. Returns the time at which it did."""
        give_up = time.monotonic() + PATIENCE
        while not condition():
            if time.monotonic() > give_up or self.process.poll() is not None:
                raise SystemExit(f"Zed never showed {what}. Its log:\n{self.log.decode(errors='replace')}")
            self.read_log()
            time.sleep(PAUSE_BETWEEN_LOOKS)
        return time.monotonic()

    def read_log(self):
        try:
            self.log += os.read(self.terminal, 65536)
        except (BlockingIOError, OSError):
            pass

    def version(self):
        """Zed's version, as the first line of its log says it."""
        self.read_log()
        return re.search(r"starting zed version ([^ ,]+)", self.log.decode(errors="replace"))[1]

    def peak_memory(self):
        """The most memory that Zed had in use so far, in MB. Waits until it hasn't grown for 3 seconds."""
        peak = 0
        unchanged_since = time.monotonic()
        while time.monotonic() - unchanged_since < 3:
            status = Path(f"/proc/{self.process.pid}/status").read_text()
            now = int(status.split("VmHWM:")[1].split()[0])
            if now != peak:
                peak, unchanged_since = now, time.monotonic()
            self.read_log()
            time.sleep(0.05)
        return peak * 1024 / 1_000_000

    def __enter__(self):
        return self

    def __exit__(self, *error):
        """Ends Zed and the helper that it starts to catch crashes. Runs at the end of `with Zed(...)`."""
        with contextlib.suppress(ProcessLookupError):  # It ended by itself, which is an error that we report.
            os.killpg(self.process.pid, signal.SIGTERM)
        self.process.wait()
        # The window stays for a moment after its program is gone. The next Zed must not take it for its own.
        while self.screen.lines_of_text():
            time.sleep(0.01)
        os.close(self.terminal)


def start_to_text(program, file, folder, screen, lines):
    """Milliseconds from the start of Zed until the first and the last of these lines show text."""
    (first_top, height), (last_top, _) = lines[0], lines[-1]

    def text_is_visible():
        return screen.text_pixels(last_top, height) and screen.text_pixels(first_top, height)

    with Zed(program, file, folder, screen) as zed:
        seen = zed.wait_until(text_is_visible, f"the text of {file}")
        return (seen - zed.started) * 1000


def warm_up(program, file, folder, screen):
    """Starts Zed once and finds out where on the screen it draws the lines of the file.

    Returns those places, the peak of memory use and the version of Zed.
    """
    with Zed(program, file, folder, screen) as zed:
        zed.wait_until(screen.lines_of_text, f"the text of {file}")
        memory = zed.peak_memory()  # This waits for some seconds, so the picture is complete afterwards.
        return screen.lines_of_text(), memory, zed.version()


def key_to_letter(program, file, folder, screen, lines):
    """Milliseconds from a key until its letter is on the screen, typing at the start of the file."""
    times = []
    typed = ""
    with Zed(program, file, folder, screen) as zed:
        zed.wait_until(lambda: len(screen.lines_of_text()) == len(lines), f"the text of {file}")
        zed.peak_memory()  # Wait until Zed is done with loading.
        keyboard = Keyboard(screen)
        keyboard.focus(screen)

        def press_and_wait(key, line, what):
            """Presses a key and waits until this line looks different. Returns the milliseconds between."""
            pause_like_a_typist()
            before = screen.text_pixels(*line)
            pressed = keyboard.press(key)
            return (zed.wait_until(lambda: screen.text_pixels(*line) != before, what) - pressed) * 1000

        for i in range(KEYS):
            line = lines[i // LETTERS_PER_LINE]
            letter = LETTERS[i % len(LETTERS)]
            times.append(press_and_wait(letter, line, f"the letter number {i + 1}"))
            typed += letter
            # Start a new line now and then, so that the letters stay on the screen.
            if (i + 1) % LETTERS_PER_LINE == 0:
                press_and_wait("Return", line, "a new line")
                typed += "\n"
        # Save, to be sure that every letter arrived and that we didn't measure something else.
        keyboard.press("s", held="Control_L")
        zed.wait_until(lambda: file.read_text().startswith(typed), "that it saved all letters")
    return times


def pause_like_a_typist():
    """Waits for a random time, so that keys don't always arrive at the same moment between two frames."""
    time.sleep(random.uniform(0.05, 0.1))


def main():
    program = os.path.abspath(sys.argv[1])
    with tempfile.TemporaryDirectory(prefix="zed-") as name:
        folder = Path(name)
        (folder / "screen").mkdir()
        (folder / "home").mkdir()
        (folder / "data/config").mkdir(parents=True)
        (folder / "data/config/settings.json").write_text(json.dumps(SETTINGS))
        small, large, huge = folder / "small.txt", folder / "1_mb.txt", folder / "100_mb.txt"
        small.write_text("port = 8080\n" * SMALL_FILE_LINES)
        large.write_text(LINE * (1_000_000 // len(LINE)))
        huge.write_text(LINE * (100_000_000 // len(LINE)))
        screen = Screen(folder / "screen")
        try:
            lines, memory, version = warm_up(program, small, folder, screen)
            assert len(lines) == SMALL_FILE_LINES, f"Found {len(lines)} lines of text on the screen."
            print(f"Version: Zed {version}\n\n| | Zed |\n|:--|--:|")
            starts = [start_to_text(program, small, folder, screen, lines) for _ in range(STARTS)]
            print(f"| Start, small file | {statistics.median(starts):.1f} ms |", flush=True)
            full_screen, _, _ = warm_up(program, large, folder, screen)
            starts = [start_to_text(program, huge, folder, screen, full_screen) for _ in range(STARTS_HUGE)]
            print(f"| Start, file of 100 MB | {statistics.median(starts):.1f} ms |", flush=True)
            times = key_to_letter(program, large, folder, screen, full_screen)
            print(f"| Key to letter, file of 1 MB | {statistics.median(times):.1f} ms |")
            print(f"| Key to letter, slowest 1 in 100 | {statistics.quantiles(times, n=100)[-1]:.1f} ms |")
            print(f"| Memory, small file | {memory:.1f} MB |")
        finally:
            screen.close()


if __name__ == "__main__":
    main()
