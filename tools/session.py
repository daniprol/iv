"""Runs an editor in a terminal of its own, for tests and measurements of the whole program."""

import fcntl
import os
import pty
import select
import signal
import struct
import termios
import time

from screen import Screen


class Session:
    """One running editor. `folder` is where it starts, its home folder, and the one with settings, `iv/init.lua`. So no
    test sees or changes the real ones. `name` is what the terminal calls itself, and `cell` is how many pixels a cell has,
    its width and its height. `variables` are more of them for the program, or other values."""

    def __init__(self, program, arguments, folder, rows=24, columns=80, name="", cell=(0, 0), variables={}):
        if not os.access(program, os.X_OK):
            raise FileNotFoundError(f"There is no program {program}.")
        self.screen = Screen(rows, columns, name)
        self.cell = cell
        # When the program last wrote something. After a `wait_for`, that is when the text was there.
        self.drawn = None
        # What the program used. Known after `exit_code`.
        self.usage = None
        # The last things that the program wrote, with all codes. If it crashed, this says why.
        self.last_output = b""
        self._exit = None
        size = self._size()
        # Only these, so that the program behaves the same on everybody's computer.
        environment = {
            "PATH": os.environ["PATH"], "LANG": "C.UTF-8", "TERM": "xterm-256color",
            "HOME": str(folder), "XDG_CONFIG_HOME": str(folder),
            "XDG_STATE_HOME": os.path.join(folder, "state"), **variables,
        }
        self.started = time.perf_counter()
        self.process, self.terminal = pty.fork()
        if self.process == 0:
            try:
                os.chdir(folder)
                fcntl.ioctl(0, termios.TIOCSWINSZ, size)
                os.execve(program, [program, *arguments], environment)
            finally:
                os._exit(127)

    def type(self, keys):
        os.write(self.terminal, keys.encode())

    def resize(self, rows, columns):
        self.screen.resize(rows, columns)
        # The system tells the program about it.
        fcntl.ioctl(self.terminal, termios.TIOCSWINSZ, self._size())

    def _size(self):
        rows, columns = self.screen.rows, self.screen.columns
        return struct.pack("HHHH", rows, columns, columns * self.cell[0], rows * self.cell[1])

    def signal(self, number):
        os.kill(self.process, number)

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
        # The terminal closes when the last program in it ends.
        while self._read(end - time.perf_counter()):
            pass
        while not self._has_ended():
            if time.perf_counter() > end:
                self.signal(signal.SIGKILL)
                raise AssertionError(f"The program did not quit. The screen:\n{self.picture()}")
            time.sleep(0.001)
        os.close(self.terminal)
        return os.waitstatus_to_exitcode(self._exit)

    def crash(self):
        """Ends the program without a chance to do anything."""
        self.signal(signal.SIGKILL)
        os.waitpid(self.process, 0)
        os.close(self.terminal)

    def close_terminal(self):
        """Closes the window that the program runs in."""
        os.close(self.terminal)
        os.waitpid(self.process, 0)

    def _has_ended(self):
        process, self._exit, self.usage = os.wait4(self.process, os.WNOHANG)
        return process != 0

    def _read(self, seconds):
        """Waits for output and puts it on the screen. Answers False if none came, or if the program is gone."""
        if not select.select([self.terminal], [], [], max(seconds, 0))[0]:
            return False
        try:
            output = os.read(self.terminal, 65536)
        except OSError:
            return False
        if not output:
            return False
        self.drawn = time.perf_counter()
        self.last_output = (self.last_output + output)[-4000:]
        self.screen.feed(output)
        if self.screen.answers:
            os.write(self.terminal, self.screen.answers)
            self.screen.answers = b""
        return True
