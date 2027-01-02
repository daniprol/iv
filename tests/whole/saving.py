"""Saves files, and compares with what Neovim leaves in them. tests/vim/saving has the cases."""

import json
import re
from pathlib import Path

from headless import run as run_headless
from session import Session
from terminals import WINDOWS

EXPECTED = Path(__file__).parents[1] / "vim/saving/expected.jsonl"
SETTINGS = {
    "nofixendofline": "iv.opt.fixendofline = false", "undofile": "", "noundofile": "iv.opt.undofile = false",
}
KEYS = {"<Esc>": "\x1b", "<CR>": "\r", "<C-r>": "\x12"}
OTHER_PROGRAM = "other program: "


def saved(path):
    return path.read_bytes().decode() if path.exists() else None


def result_in_iv(iv, folder, case):
    """What is in the file and in its copy after the keys."""
    folder.mkdir()
    (folder / "iv").mkdir()
    settings = "\n".join(SETTINGS[name] for name in case["set"].split())
    (folder / "iv/init.lua").write_text(settings)
    if case["file"] is not None:
        (folder / "file").write_bytes(case["file"].encode())
    for part in case["keys"].split(" || "):
        if part.startswith(OTHER_PROGRAM):
            text = part.removeprefix(OTHER_PROGRAM).replace("\\n", "\n")
            (folder / "file").write_text(text)
            continue
        session = Session(iv, ["file"], folder)
        # Before iv is there, the terminal keeps keys such as Ctrl-R for itself.
        session.wait_for("NORMAL")
        session.type(re.sub("<[^>]+>", lambda key: KEYS[key[0]], part))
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


def test_undo_files_are_private_and_serve_the_first_key(iv, folder):
    (folder / "file").write_text("one\n")
    first = Session(iv, ["file"], folder)
    first.wait_for("NORMAL")
    first.type("x:wq\r")
    assert first.exit_code() == 0
    undo = folder / "state/iv/undo"
    # On Windows, the folder of a person is private already.
    if not WINDOWS:
        assert undo.stat().st_mode & 0o777 == 0o700
        assert [file.stat().st_mode & 0o777 for file in undo.iterdir()] == [0o600]
    # Without a screen, nothing gives iv time to read the steps before the key.
    code, _, said = run_headless(iv, folder, "-k", "u", "-c", "w", "file")
    assert code == 0, said
    assert (folder / "file").read_text() == "one\n"
