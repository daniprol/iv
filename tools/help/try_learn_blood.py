#!/usr/bin/env python3
"""Does what docs/help/inside/learn-blood.md says, in a copy of iv, so that no step in it stops working.

    tools/help/try_learn_blood.py
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
GUIDE = ROOT / "docs" / "help" / "inside" / "learn-blood.md"


def main() -> None:
    # In the order of the guide. The first one is only for reading.
    _, command, line, tests, better_command, better_test = re.findall(r"```blood\n(.*?)```", GUIDE.read_text(), re.DOTALL)
    with tempfile.TemporaryDirectory() as folder:
        copy = pathlib.Path(folder) / "iv"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("target", ".git", "node_modules", "docs"))
        new = copy / "iv" / "word_count"
        new.mkdir()
        (new / "word_count.blood").write_text(command)
        (new / "word_count_tests.blood").write_text(tests)
        commands = copy / "iv" / "commands.blood"
        before = re.search(r'.*title: "Changing the text".*\n', commands.read_text())
        commands.write_text(commands.read_text().replace(before[0], before[0] + line))
        run_tests(copy)

        start, end = command.index("priv fn words_command"), command.index("priv fn count_words")
        (new / "word_count.blood").write_text(command[:start] + better_command + "\n" + command[end:])
        (new / "word_count_tests.blood").write_text(tests + "\n" + better_test)
        run_tests(copy)


def run_tests(copy: pathlib.Path) -> None:
    result = subprocess.run(["blood", "test", "-k", "words", "-k", "only that one counts"], cwd=copy, capture_output=True, text=True)
    print(result.stdout[-400:])
    if result.returncode != 0:
        sys.exit(f"The guide doesn't work any more:\n{result.stdout}{result.stderr}")


if __name__ == "__main__":
    main()
