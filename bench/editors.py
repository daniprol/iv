"""Measures iv, Neovim and Helix in the same terminal, for docs/speed.md. Zed has a window, so it has bench/zed.py.

    python3 bench/editors.py target/iv path/to/nvim path/to/hx
"""

import os
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import measure

ROWS = [
    ("Start, small file", "ms", measure.start, 50, statistics.median),
    ("Start, file of 100 MB", "ms", measure.start_large, 5, statistics.median),
    ("Start until a letter can be typed, file of 100 MB", "ms", measure.start_typing_large, 5, statistics.median),
    ("Key to letter, file of 1 MB", "ms", measure.keys, 1, lambda plays: statistics.median(plays[0])),
    ("Key to letter, slowest 1 in 100", "ms", measure.keys, 1, lambda plays: statistics.quantiles(plays[0], n=100)[-1]),
    ("Memory, small file", "MB", measure.memory, 5, statistics.median),
]


def all_editors(iv, nvim, helix):
    """Each with line numbers and one key of our own."""
    return [
        measure.iv(iv),
        measure.Editor(
            "Neovim", nvim, "nvim/init.lua",
            "vim.opt.number = true\nvim.keymap.set('n', '<C-q>', '<cmd>quit<cr>')\n",
            "-- INSERT --",
        ),
        measure.Editor(
            "Helix", helix, "helix/config.toml",
            "[editor]\nline-number = 'absolute'\n\n[keys.normal]\nC-q = ':quit'\n",
            " INS ",
        ),
    ]


def version(editor):
    return subprocess.run([editor.program, "--version"], capture_output=True, text=True).stdout.splitlines()[0]


def main():
    editors = all_editors(*(os.path.abspath(path) for path in sys.argv[1:4]))
    print("Versions: " + ", ".join(version(editor) for editor in editors) + "\n")
    print("| | " + " | ".join(editor.name for editor in editors) + " |")
    print("|:--|" + "--:|" * len(editors))
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name)
        measure.prepare(folder, editors)
        for what, unit, sample, rounds, summary in ROWS:
            samples = {editor.name: [] for editor in editors}
            for _ in range(rounds):
                for editor in editors:
                    samples[editor.name].append(sample(editor, folder))
            numbers = (f"{summary(samples[editor.name]):.1f} {unit}" for editor in editors)
            print(f"| {what} | {' | '.join(numbers)} |", flush=True)


if __name__ == "__main__":
    main()
