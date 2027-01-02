"""Runs a program, and passes on what it reads and writes, as a slow or broken line would: slow_line.py FOLDER PROGRAM [ARGUMENT] ..

Files in FOLDER say what the line is like, and they may change at any time. `delay` has the seconds that everything takes in each
direction. If there is a file `cut`, the connection is broken, and who tries to connect gets to hear its text. If there is a file `frozen`, nothing arrives. See other_computer.py."""

import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

folder = Path(sys.argv[1])


def delay():
    try:
        return float((folder / "delay").read_text() or 0)
    except FileNotFoundError:
        return 0.0


def carry(source, target):
    """Reads and writes in two threads, because more can be on its way at the same time."""
    on_the_way = queue.Queue()

    def read():
        while True:
            data = os.read(source, 65536)
            on_the_way.put((time.monotonic() + delay(), data))
            if not data:
                return

    def write():
        while True:
            arrives, data = on_the_way.get()
            time.sleep(max(arrives - time.monotonic(), 0))
            while (folder / "frozen").exists():
                time.sleep(0.05)
            try:
                while data:
                    data = data[os.write(target, data):]
                    if not data:
                        break
                else:
                    os.close(target)
                    return
            except OSError:
                return

    threading.Thread(target=read, daemon=True).start()
    threading.Thread(target=write, daemon=True).start()


def end(code):
    # Without waiting for the threads.
    sys.stderr.flush()
    os._exit(code)


if (folder / "cut").exists():
    sys.stderr.write((folder / "cut").read_text())
    end(255)
program = subprocess.Popen(sys.argv[2:], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
carry(0, os.dup(program.stdin.fileno()))
program.stdin.close()
carry(program.stdout.fileno(), 1)
while program.poll() is None:
    if (folder / "cut").exists():
        program.kill()
        sys.stderr.write("Connection to web closed by remote host.\n")
        end(255)
    time.sleep(0.02)
# The last words are still on their way.
time.sleep(delay() + 0.1)
end(program.returncode)
