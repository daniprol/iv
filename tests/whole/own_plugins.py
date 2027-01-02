"""`iv new-plugin` and `iv build`. tests/build tries them with the real Blood, which takes minutes. Here a script stands for it."""

import shutil
import sys

from git_signs import git
from install import PROJECT, Computer
from session import Session

# Builds a program that says what it has. Like the real one, it is in `bin` before the system's folders.
FAKE_BLOOD = """#!/bin/sh
if [ "$1" = --version ]; then echo blood 0.0.0; exit; fi
if grep -q mistake plugins/words/plugin.blood; then echo "a mistake in plugins/words/plugin.blood:1:1" >&2; exit 1; fi
# It gets: build PROGRAM --release -o PLACE
{ echo "#!/bin/sh"; echo "echo $2 with ${BLOOD_CC:-the usual Clang}"; echo "cat <<'END'"; cat workspace.blood main_loop/built.blood; echo END; } > "$5"
chmod +x "$5"
"""


def prepare(iv, folder):
    """A computer with an installed iv, something that stands for Blood, and the four files of iv's source that `iv build` changes."""
    computer = Computer(folder)
    tools = folder / "tools"
    tools.mkdir()
    for name, text in {"blood": FAKE_BLOOD, "clang": "#!/bin/sh\n"}.items():
        (tools / name).write_text(text)
        (tools / name).chmod(0o755)
    source = folder / "source"
    for file in ["workspace.blood", "main_loop/package.blood", "main_loop/plugins.blood", "main_loop/built.blood", ".gitignore"]:
        (source / file).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(PROJECT / file, source / file)
    git(source, "init", "-q")
    git(source, "add", ".")
    git(source, "commit", "-qm", "Start")
    computer.environment["IV_SOURCE"] = str(source)
    computer.environment["PATH"] = f"{tools}:{computer.environment['PATH']}"
    computer.program.parent.mkdir(parents=True)
    shutil.copy(iv, computer.program)
    data = computer.home / ".local/share/iv"
    (data / "build/target").mkdir(parents=True)
    (data / "installed-files").write_text(f"{computer.program}\n")
    (computer.home / ".config/iv").mkdir(parents=True)
    return computer


def test_makes_a_plugin_in_lua(iv, folder):
    computer = Computer(folder)
    code, output = computer.run(iv, "new-plugin", "my-words")
    assert code == 0 and 'iv.pack.add("~/my-words")' in output, output
    (computer.home / "iv").mkdir()
    (computer.home / "iv/init.lua").write_text('iv.pack.add("~/my-words", { options = { noun = "mots" } })\n')
    (computer.home / "a.txt").write_text("one two\nthree\n")
    session = Session(iv, ["a.txt"], computer.home)
    session.wait_for("one two")
    session.type(" w")
    session.wait_for("3 mots")
    session.type(":q!\r")
    assert session.exit_code() == 0
    code, output = computer.run(iv, "new-plugin", "my-words")
    assert code == 2 and "already" in output


def test_builds_an_iv_with_a_plugin_in_blood(iv, folder):
    computer = prepare(iv, folder)
    program, settings = str(computer.program), computer.home / ".config/iv/init.lua"
    code, output = computer.run(program, "build", "--yes")
    assert code == 0 and "nothing to build" in output, output

    computer.run(program, "new-plugin", "words", "--blood")
    settings.write_text('iv.pack.add("~/words")\n')
    plugin = computer.home / "words/plugin.blood"
    text = plugin.read_text()
    plugin.write_text("mistake")
    code, output = computer.run(program, "build", "--yes")
    assert code == 2 and f"a mistake in {plugin}:1:1" in output, output

    plugin.write_text(text)
    code, output = computer.run(program, "build", answers=[""])
    assert code == 1 and "words: can only touch your texts" in output, output
    code, output = computer.run(program, "build", answers=["y"])
    assert code == 0 and "Done." in output, output
    code, output = computer.run(program)
    assert '"plugins/words", "plugins/git_signs"' in output and 'iv.BloodPlugin { name: "words", commit: "" }' in output, output


def test_does_not_build_without_all_plugins(iv, folder):
    """The new iv would lack one, and somebody would wonder why."""
    computer = prepare(iv, folder)
    for line, problem in [('iv.pack.add("~/nothing")', "There is no folder"), ("nothing.x = 1", "init.lua:1:")]:
        (computer.home / ".config/iv/init.lua").write_text(line)
        code, output = computer.run(str(computer.program), "build", "--yes")
        assert code == 2 and problem in output, output


def test_builds_iv_in_a_window_too(iv, folder):
    """If this computer lacks what the window needs, the terminal gets the plugins all the same. On a Mac, the window is an app."""
    computer = prepare(iv, folder)
    program, window = str(computer.program), computer.program.with_name("iv-window")
    window.write_text("the old one")
    computer.run(program, "new-plugin", "words", "--blood")
    (computer.home / ".config/iv/init.lua").write_text('iv.pack.add("~/words")\n')
    source = folder / "source"
    (source / "tools").mkdir()
    (source / "tools/prepare_linux_window.sh").write_text('echo "sudo get everything" >&2; exit 1\n')
    (source / "tools/make_app.sh").write_text('mkdir -p "$2/iv.app"; cp "$1" "$2/iv.app/"\n')
    git(source, "add", ".")
    git(source, "commit", "-qm", "Lack something")
    if sys.platform == "linux":
        shutil.copy(computer.program, folder / "iv")
        code, output = computer.run(program, "build", "--yes")
        assert code == 0 and "sudo get everything" in output and window.read_text() == "the old one", output
        shutil.copy(folder / "iv", computer.program)
    (source / "tools/prepare_linux_window.sh").write_text("")
    git(source, "commit", "-qam", "Have everything")
    code, output = computer.run(program, "build", "--yes")
    assert code == 0 and "stays as it is" not in output, output
    new = window if sys.platform == "linux" else computer.home / "Applications/iv.app/iv-window"
    compiler = "wgpu-clang" if sys.platform == "linux" else "the usual Clang"
    assert "app_window.main with" in new.read_text() and compiler in new.read_text() and '"plugins/words"' in new.read_text()
