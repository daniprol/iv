"""A terminal without a window, with a program in it. The systems have two ways to make one, and both classes here do the same."""

import os
import signal
import struct
import subprocess
import sys
import time

WINDOWS = sys.platform == "win32"
if not WINDOWS:
    import fcntl
    import pty
    import select
    import termios


class UnixTerminal:
    def __init__(self, program, arguments, folder, environment, rows, columns, cell):
        self.cell = cell
        # What the program used. Known after `has_ended`.
        self.usage = None
        self._exit = None
        size = self._size(rows, columns)
        self.process, self.terminal = pty.fork()
        if self.process == 0:
            try:
                os.chdir(folder)
                fcntl.ioctl(0, termios.TIOCSWINSZ, size)
                os.execve(program, [program, *arguments], environment)
            finally:
                os._exit(127)

    def read(self, seconds):
        """What the program writes within this time, or nothing if it doesn't, or is gone."""
        if not select.select([self.terminal], [], [], max(seconds, 0))[0]:
            return b""
        try:
            return os.read(self.terminal, 65536)
        except OSError:
            return b""

    def rest(self):
        """Waits for a millisecond."""
        time.sleep(0.001)

    def write(self, data):
        os.write(self.terminal, data)

    def resize(self, rows, columns):
        # The system tells the program about it.
        fcntl.ioctl(self.terminal, termios.TIOCSWINSZ, self._size(rows, columns))

    def _size(self, rows, columns):
        return struct.pack("HHHH", rows, columns, columns * self.cell[0], rows * self.cell[1])

    def signal(self, number):
        os.kill(self.process, number)

    def kill(self):
        self.signal(signal.SIGKILL)

    def has_ended(self):
        process, self._exit, self.usage = os.wait4(self.process, os.WNOHANG)
        return process != 0

    def exit_code(self):
        """Once it has ended. If a signal ended it, this is the signal's number, negative."""
        return os.waitstatus_to_exitcode(self._exit)

    def close(self):
        """Like closing the window that the program runs in."""
        os.close(self.terminal)


class WindowsTerminal:
    """What programs write goes through Windows, which writes it again in its own way. So the codes differ, and the picture is the
    same. Needs `pip install pywinpty`."""

    def __init__(self, program, arguments, folder, environment, rows, columns, cell):
        import ctypes
        import winpty
        self._system = ctypes.WinDLL("kernel32", use_last_error=True)
        self._system.OpenProcess.restype = ctypes.c_void_p
        self._gone = winpty.WinptyError
        self.usage = None
        self._pty = winpty.PTY(columns, rows, backend=winpty.Backend.ConPTY)
        # Without these, Windows itself doesn't work.
        for name in ["SystemRoot", "SystemDrive", "ComSpec", "PATHEXT", "TEMP", "TMP"]:
            environment = {name: os.environ[name], **environment}
        self._pty.spawn(
            program, cmdline=" " + subprocess.list2cmdline(arguments), cwd=str(folder),
            env="".join(f"{name}={value}\0" for name, value in environment.items()),
        )
        self.process = self._pty.pid
        # It still tells us about the program when the terminal is closed. The number allows to wait for it and to ask for its exit code.
        self._handle = ctypes.c_void_p(self._system.OpenProcess(0x0010_1000, False, self.process))

    def read(self, seconds):
        end = time.perf_counter() + seconds
        while True:
            try:
                if text := self._pty.read(blocking=False):
                    return text.encode(errors="replace")
            except self._gone:
                return b""
            if time.perf_counter() >= end:
                return b""
            self.rest()

    def rest(self):
        """Waits for a millisecond. Not with `time.sleep`: after a terminal is closed, that sometimes never comes back (8 of 332 times). It
        waits for a timer of Windows, and something seems to close the timer meanwhile. This needs nothing that can be closed."""
        self._system.Sleep(1)

    def write(self, data):
        self._pty.write(data.decode())

    def resize(self, rows, columns):
        self._pty.set_size(columns, rows)

    def signal(self, number):
        os.kill(self.process, number)

    def kill(self):
        # Every signal that Windows doesn't know ends a program at once.
        self.signal(signal.SIGTERM)

    def has_ended(self):
        return self._system.WaitForSingleObject(self._handle, 0) == 0

    def exit_code(self):
        from ctypes import byref, c_ulong
        code = c_ulong()
        self._system.GetExitCodeProcess(self._handle, byref(code))
        return code.value

    def close(self):
        # The terminal goes away with the last thing that knows it.
        del self._pty


Terminal = WindowsTerminal if WINDOWS else UnixTerminal


def is_running(process):
    """`process` is the number that the system knows a program by."""
    if WINDOWS:
        # There, `os.kill` with 0 would stop it.
        listed = subprocess.run(["tasklist", "/nh", "/fo", "csv", "/fi", f"pid eq {process}"], capture_output=True, text=True)
        return f'"{process}"' in listed.stdout
    try:
        os.kill(process, 0)
        return True
    except ProcessLookupError:
        return False


def make_program(path, code):
    """A program in Python that others start by its name alone, without `.py`, when its folder is in the PATH."""
    path.parent.mkdir(exist_ok=True)
    if WINDOWS:
        path.with_suffix(".py").write_text(code)
        path.with_suffix(".cmd").write_text(f'@"{sys.executable}" "%~dpn0.py" %*\n')
    else:
        path.write_text(f"#!{sys.executable}\n{code}")
        path.chmod(0o755)
