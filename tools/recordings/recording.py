"""Plays iv in a terminal, and keeps what it writes with the time of each piece. draw.js makes pictures of that."""

import base64
import json
import os
import pathlib
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
IV = HERE.parents[1]
WORK = IV / "target/recordings"
sys.path.insert(0, str(HERE.parent))

from session import Session  # noqa: E402

os.environ["PATH"] = f"{WORK}/node_modules/.bin:{os.environ['PATH']}"


class Recording:
    def __init__(self, project, file, rows=26, columns=96):
        self.size = {"rows": rows, "columns": columns}
        self.events = []
        # `cd`, because Session starts a program in the folder that also has its settings.
        start = WORK / f"start-{project.parent.name}.sh"
        start.write_text(f'#!/bin/sh\ncd "{project}" && exec "{IV}/target/iv" "$@"\n')
        start.chmod(0o755)
        self.session = Session(str(start), [file], project.parent, rows, columns, variables={"COLORTERM": "truecolor"})
        feed = self.session.screen.feed

        def keep(output):
            self.events.append([time.perf_counter(), base64.b64encode(output).decode()])
            feed(output)

        self.session.screen.feed = keep

    def say(self, keys, text):
        """Shows the keys and what they do, above iv."""
        self.events.append([time.perf_counter(), None, keys, text])

    def hold(self, seconds):
        end = time.perf_counter() + seconds
        while (left := end - time.perf_counter()) > 0:
            self.session._read(left)

    def type(self, keys, pause=0.07):
        """Types one key after the other, as a person does."""
        for key in keys:
            self.session.type(key)
            self.hold(pause)

    def wait_for(self, text):
        self.session.wait_for(text, 15)

    def begin(self):
        """What iv has done before this is not in the recording, only how the screen looks then."""
        self.first = time.perf_counter()

    def save(self, name):
        last = time.perf_counter()
        (WORK / f"{name}.json").write_text(json.dumps({**self.size, "first": self.first, "last": last, "events": self.events}))
        self.session.type("\x1b\x1b:quitall!\r")
        self.hold(0.3)
