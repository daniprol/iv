"""Saves files, and compares with what Neovim leaves in them. tests/vim/saving has the cases."""

import json
import re
from pathlib import Path

from session import Session

EXPECTED = Path(__file__).parents[1] / "vim/saving/expected.jsonl"
KEYS = {"<Esc>": "\x1b", "<CR>": "\r", "<C-r>": "\x12"}


def saved(path):
    return path.read_bytes().decode() if path.exists() else None


def result_in_iv(iv, folder, case):
    """What is in the file and in its copy after the keys."""
    folder.mkdir()
    (folder / "iv").mkdir()
    settings = "iv.opt.fixendofline = false" if case["set"] == "nofixendofline" else ""
    (folder / "iv/init.lua").write_text(settings)
    if case["file"] is not None:
        (folder / "file").write_bytes(case["file"].encode())
    session = Session(iv, ["file"], folder)
    # Before iv is there, the terminal keeps keys such as Ctrl-R for itself.
    session.wait_for("NORMAL")
    session.type(re.sub("<[^>]+>", lambda key: KEYS[key[0]], case["keys"]))
    assert session.exit_code() == 0, case["keys"]
    return {"result": saved(folder / "file"), "copy": saved(folder / "copy")}


def test_leaves_the_same_in_a_file_as_neovim(iv, folder):
    cases = [json.loads(line) for line in EXPECTED.read_text().splitlines()]
    assert cases
    different = []
    for number, case in enumerate(cases):
        result = result_in_iv(iv, folder / str(number), case)
        if result != {"result": case["result"], "copy": case["copy"]}:
            different.append(f"{case}\n    iv: {result}")
    assert not different, "\n".join(different)
