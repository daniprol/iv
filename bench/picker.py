"""Measures the picker in a folder with 100,000 files. Not part of tools/bench.sh, because making the files takes a while.

    python3 bench/picker.py target/iv
"""

import re
import statistics
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "tools"))
from session import Session  # noqa: E402

FILES = 100_000
TIMES = 10
WORDS = "main app editor buffer view window search index config server client parser token model route page".split()


def make_files(folder):
    for number in range(FILES):
        if number % 100 == 0:
            inside = folder / WORDS[number // 100 % 16] / f"{WORDS[number // 1600 % 16]}{number // 100}"
            inside.mkdir(parents=True)
        (inside / f"{WORDS[number % 16]}_{WORDS[number // 16 % 16]}{number}.txt").write_text("some words\n" * 20)


def measure(iv, folder):
    """Milliseconds until the first files are in the list, until all are, until a letter has its results, and until
    the text of all files was looked through."""
    first, all_files, letters, text = [], [], [], []
    for _ in range(TIMES):
        session = Session(iv, [], folder, rows=40, columns=120)
        session.wait_for("NORMAL")
        start = time.perf_counter()
        session.type("\x10")
        session.wait_until(lambda screen: re.search(r"[1-9]\d* of \d", screen.text()), "the first file")
        first.append(session.drawn - start)
        session.wait_until(lambda screen: f"{FILES} of {FILES} " in screen.text(), "all files")
        all_files.append(session.drawn - start)
        query = ""
        for letter in "editor17":
            query += letter
            start = time.perf_counter()
            session.type(letter)
            # While a search goes on, there is a … behind the numbers.
            session.wait_until(lambda screen: re.search(rf"│ {query} +\d+ of {FILES} ", screen.text()), query)
            letters.append(session.drawn - start)
        session.type("\x1b")
        session.type(":pick text\r")
        start = time.perf_counter()
        session.type("nowhere")
        session.wait_until(lambda screen: f"0 in {FILES} files " in screen.text(), "the end of the search", seconds=60)
        text.append(session.drawn - start)
        session.type("\x1b:q\r")
        session.exit_code()
    return {"first files": first, "all files": all_files, "a letter": letters, "text in all files": text}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        make_files(Path(folder))
        for name, seconds in measure(str(Path(sys.argv[1]).resolve()), Path(folder)).items():
            print(f"{name}: median {statistics.median(seconds) * 1000:.1f} ms, worst {max(seconds) * 1000:.1f} ms")
