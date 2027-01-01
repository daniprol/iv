"""Writes `index.txt`: every key in the help of Neovim, `:help index`. A test looks if iv knows what it does with each.

    python3 tests/vim/read_index.py /opt/nvim/share/nvim/runtime/doc/index.txt > tests/vim/index.txt

Each line has a mode and keys, written as in iv's settings: `normal <C-w>v`.
"""

import re
import sys

MODES = {
    "1. Insert mode": "insert",
    "2. Normal mode": "normal",
    "2.1 Text objects": "operator",
    "2.2 Window commands": "normal",
    "2.3 Square bracket": "normal",
    "2.4 Commands starting": "normal",
    "2.5 Commands starting": "normal",
    "2.6 Operator-pending": "operator",
    "3. Visual mode": "visual",
}
# Keys without a use, those that only start longer ones, and those that do the same with and without Ctrl.
LEFT_OUT = re.compile(r'not used|reserved for extensions|^"$|^window commands|^square bracket command|^extended commands'
                      r'|^commands starting with|^same as "CTRL-W .')
SPECIAL = {"<NL>": "<C-j>", "<S-NL>": "<S-CR>", "<Space> to '~'": "", '"``"': "``"}


def written(keys):
    """`["x]d{motion}` is `d`, and `CTRL-W v` is `<C-w>v`."""
    keys = SPECIAL.get(keys, keys)
    keys = re.sub(r'^(\["x\]|\[count\]|\{count\})', "", keys)
    keys = re.sub(r"CTRL-SHIFT-(\S)", lambda found: f"<C-S-{found[1].lower()}>", keys)
    keys = re.sub(r"CTRL-(<\w+>|\S)", lambda found: f"<C-{found[1].strip('<>') if len(found[1]) > 1 else found[1].lower()}>", keys)
    keys = re.sub(r"\{[^}]+\}", "", keys)
    return keys.replace(" ", "")


def lines_of_index(text):
    mode = None
    for line in text.splitlines():
        for title, name in MODES.items():
            if line.startswith(title):
                mode = name
        if line.startswith(("4. Command-line", "X submode", "*i_CTRL-X_index*", "Completion mode", "Popup")):
            mode = None
        # A tag or nothing, a tab, the keys, a tab, and what they do.
        parts = re.match(r"^(?:\|\S+\|)?\t+([^\t]+?)\t+(.*)$", line)
        if not mode or not parts or line.startswith("\t\t"):
            continue
        keys, about = parts[1].strip(), re.sub(r"^[12 ,]+\t*", "", parts[2])
        if keys.startswith(("Char", "Command")) or LEFT_OUT.search(about):
            continue
        yield mode, keys


if __name__ == "__main__":
    seen = set()
    with open(sys.argv[1], encoding="utf-8") as index:
        for mode, keys in lines_of_index(index.read()):
            line = f"{mode} {written(keys)}"
            if line not in seen and written(keys):
                seen.add(line)
                print(line)
