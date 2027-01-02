"""Runs an editor in a terminal of its own, for tests and measurements of the whole program."""

import os
import time

from screen import Screen
from terminals import WINDOWS, Terminal


class Session:
    """One running editor. `folder` is where it starts, its home folder, and the one with settings, `iv/init.lua`. So no
    test sees or changes the real ones. `name` is what the terminal calls itself, and `cell` is how many pixels a cell has,
    its width and its height. `variables` are more of them for the program, or other values."""

    def __init__(self, program, arguments, folder, rows=24, columns=80, name="", cell=(0, 0), variables={}):
        if not os.access(program, os.X_OK):
            raise FileNotFoundError(f"There is no program {program}.")
        self.screen = Screen(rows, columns, name)
        # When the program last wrote something. After a `wait_for`, that is when the text was there.
        self.drawn = None
        # The last things that the program wrote, with all codes. If it crashed, this says why.
        self.last_output = b""
        # Only these, so that the program behaves the same on everybody's computer.
        environment = {
            "PATH": os.environ["PATH"], "LANG": "C.UTF-8", "TERM": "xterm-256color",
            "HOME": str(folder), "XDG_CONFIG_HOME": str(folder),
            "XDG_STATE_HOME": os.path.join(folder, "state"), **variables,
        }
        if WINDOWS:
            environment.update({"USERPROFILE": str(folder), "LOCALAPPDATA": environment["XDG_STATE_HOME"]})
        self.started = time.perf_counter()
        self._terminal = Terminal(program, arguments, folder, environment, rows, columns, cell)

    def type(self, keys):
        self._terminal.write(keys.encode())

    def resize(self, rows, columns):
        self.screen.resize(rows, columns)
        self._terminal.resize(rows, columns)

    def signal(self, number):
        self._terminal.signal(number)

    @property
    def usage(self):
        """What the program used. Known after `exit_code`."""
        return self._terminal.usage

    def wait_for(self, text, seconds=10):
        """Waits until `text` is on the screen. If it is there already, this doesn't wait."""
        self.wait_until(lambda screen: text in screen.text(), repr(text), seconds)

    def wait_until(self, is_true, what, seconds=10):
        """Waits until `is_true(screen)`. `what` says in an error what was missing."""
        end = time.perf_counter() + seconds
        while self.screen.is_half_drawn or not is_true(self.screen):
            if not self._read(end - time.perf_counter()):
                raise AssertionError(f"{what} did not appear. The screen:\n{self.picture()}")

    def read_what_is_there(self):
        """Takes what the program has written so far, without waiting for more."""
        while self._read(0):
            pass

    def picture(self):
        """The screen with a frame, for messages."""
        edge = "+" + "-" * self.screen.columns + "+"
        return "\n".join([edge, *("|" + line for line in self.screen.lines()), edge])

    def exit_code(self, seconds=10):
        """Waits for the end of the program. If a signal ended it, this is the signal's number, negative."""
        end = time.perf_counter() + seconds
        # On Windows, the terminal stays open when the program ends. Elsewhere it closes with the last program in it.
        while self._read(0.02 if WINDOWS else end - time.perf_counter()) or (WINDOWS and not self._terminal.has_ended()):
            if time.perf_counter() > end:
                break
        while not self._terminal.has_ended():
            if time.perf_counter() > end:
                self._terminal.kill()
                raise AssertionError(f"The program did not quit. The screen:\n{self.picture()}")
            time.sleep(0.001)
        self._terminal.close()
        return self._terminal.exit_code()

    def close_terminal(self):
        """Like somebody who closes the window that the program runs in."""
        self._terminal.close()
        self._wait_for_end()

    def crash(self):
        """Ends the program without a chance to do anything."""
        self._terminal.kill()
        # On a Mac, a program only ends when somebody has read what it wrote, or when nobody can any more.
        self._terminal.close()
        self._wait_for_end()

    def close_terminal(self):
        """Closes the window that the program runs in."""
        self._terminal.close()
        self._wait_for_end()

    def _wait_for_end(self):
        while not self._terminal.has_ended():
            time.sleep(0.001)

    def _read(self, seconds):
        """Waits for output and puts it on the screen. Answers False if none came, or if the program is gone."""
        output = self._terminal.read(seconds)
        if not output:
            return False
        self.drawn = time.perf_counter()
        self.last_output = (self.last_output + output)[-4000:]
        self.screen.feed(output)
        if self.screen.answers:
            self._terminal.write(self.screen.answers)
            self.screen.answers = b""
        return True
