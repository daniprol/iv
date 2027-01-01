"""Runs iv in a terminal of its own, for tests and measurements of the whole program."""

import fcntl
import os
import pty
import re
import select
import signal
import struct
import termios
import time

ESCAPE_CODES = re.compile(rb"\x1b\[[0-9;?<>=:]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(\x07|\x1b\\)|\x1b[P_][^\x1b]*\x1b\\|\x1b.")


class Session:
    """One running iv. `settings` is a folder with `iv/init.lua` in it. Recovery files go to `state` in there."""

    def __init__(self, program, arguments, settings, rows=24, columns=80):
        self.output = b""
        # When the text of the last `wait_for` was there.
        self.drawn = None
        self.started = time.perf_counter()
        self.process, self.terminal = pty.fork()
        if self.process == 0:
            os.environ.update(TERM="xterm-256color", XDG_CONFIG_HOME=str(settings),
                              XDG_STATE_HOME=os.path.join(settings, "state"))
            fcntl.ioctl(0, termios.TIOCSWINSZ, struct.pack("HHHH", rows, columns, 0, 0))
            os.execv(program, [program, *arguments])

    def type(self, keys):
        os.write(self.terminal, keys.encode())

    def wait_for(self, text, seconds=5):
        """Waits until `text` is drawn after everything that was waited for before. Answers the seconds it took."""
        start = time.perf_counter()
        while text not in self.screen():
            if time.perf_counter() - start > seconds or not self._read(0.05):
                raise AssertionError(f"{text!r} did not appear. The screen got: {self.screen()!r}")
        self.drawn = time.perf_counter()
        self.output = b""
        return self.drawn - start

    def screen(self):
        """What was drawn since the last `wait_for`, without colours and cursor movements."""
        return ESCAPE_CODES.sub(b"", self.output).decode(errors="replace")

    def exit_code(self, seconds=5):
        """Waits for the end of the program."""
        end = time.perf_counter() + seconds
        while time.perf_counter() < end:
            self._read(0.01)
            process, status = os.waitpid(self.process, os.WNOHANG)
            if process:
                os.close(self.terminal)
                return os.waitstatus_to_exitcode(status)
        os.kill(self.process, 9)
        os.waitpid(self.process, 0)
        os.close(self.terminal)
        raise AssertionError(f"iv did not quit. The screen got: {self.screen()!r}")

    def crash(self):
        """Ends the program without a chance to do anything."""
        os.kill(self.process, signal.SIGKILL)
        os.waitpid(self.process, 0)
        os.close(self.terminal)

    def close_terminal(self):
        """Closes the window that the program runs in."""
        os.close(self.terminal)
        os.waitpid(self.process, 0)

    def _read(self, seconds):
        """Answers False when the program has closed the terminal."""
        if not select.select([self.terminal], [], [], seconds)[0]:
            return True
        try:
            self.output += os.read(self.terminal, 65536)
            return True
        except OSError:
            return False
