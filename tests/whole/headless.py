"""`iv --headless`: edits files without a screen, as scripts use it."""

import os
import subprocess

from git_signs import git
from plugins import make_plugin
from terminals import WINDOWS


def run(iv, folder, *arguments, text=b""):
    """Answers the exit code, the output and the error output. `text` is the standard input."""
    environment = {
        "PATH": os.environ["PATH"], "HOME": str(folder), "XDG_CONFIG_HOME": str(folder), "XDG_STATE_HOME": str(folder / "state"),
    }
    if WINDOWS:
        environment.update({"USERPROFILE": str(folder), "LOCALAPPDATA": str(folder / "state")})
    # If iv waited for somebody, this would fail after 20 seconds.
    result = subprocess.run([iv, "--headless", *arguments], cwd=folder, env=environment, input=text, capture_output=True, timeout=20)
    return result.returncode, result.stdout, result.stderr.decode()


def write_settings(folder, source):
    (folder / "iv").mkdir(exist_ok=True)
    (folder / "iv/init.lua").write_text(source)


def test_does_all_steps_with_each_file(iv, folder):
    for name in ["a.txt", "b.txt"]:
        (folder / name).write_text("one\ntwo\n")
    answer = run(iv, folder, "-c", "%s/o/0/g", "-k", "ggdd", "-k", "A!", "-c", "w", "a.txt", "b.txt")
    assert answer == (0, b"", "Saved a.txt.\nSaved b.txt.\n"), answer
    assert [(folder / name).read_text() for name in ["a.txt", "b.txt"]] == ["tw0!\n", "tw0!\n"]


def test_a_step_that_fails_ends_the_work_on_its_file(iv, folder):
    """Nothing half done is saved, and the next file still gets its turn."""
    for steps, problem in [
        (["-k", "x", "-c", "s/n/m/"], "a.txt: s/n/m/: There is no n in these lines."),
        (["-c", "s/n/N/"], "a.txt: s/n/N/: There is no n in these lines."),
        (["-k", "fnx"], "a.txt: fnx: The key n can't do anything there, so iv has stopped."),
        (["-c", "s/$/!/", "-k", "/n<CR>x"], "a.txt: /n<CR>x: There is no n in this text."),
    ]:
        (folder / "a.txt").write_text("old\n")
        (folder / "b.txt").write_text("one\nn\n")
        code, output, said = run(iv, folder, *steps, "-c", "w", "a.txt", "b.txt")
        assert (code, output) == (1, b"") and problem in said and "Saved b.txt." in said, said
        assert (folder / "a.txt").read_text() == "old\n"


def test_says_if_a_text_is_not_saved(iv, folder):
    (folder / "a.txt").write_text("old\n")
    code, _, said = run(iv, folder, "-k", "x", "a.txt")
    assert code == 1 and said.startswith("a.txt isn't saved."), said
    assert run(iv, folder, "-k", "x", "-c", "q!", "a.txt") == (0, b"", "")
    assert (folder / "a.txt").read_text() == "old\n"
    # And the next iv doesn't offer to bring anything back.
    assert not (folder / "state/iv/recovery").exists()


def test_is_a_filter(iv, folder):
    """The encoding and the line ends stay as they are."""
    for encoding in ["utf-8", "latin-1", "utf-16"]:
        text = "café\r\nzwei\r\n"
        code, output, said = run(iv, folder, "-c", "1s/$/!/", "-", text=text.encode(encoding))
        assert (code, output.decode(encoding), said) == (0, "café!\r\nzwei\r\n", ""), output
    code, output, _ = run(iv, folder, "-c", "nosuch", "-", text=b"one\n")
    assert (code, output) == (1, b"")
    long = b"a line\n" * 100_000
    assert run(iv, folder, "-k", "G", "-", text=long) == (0, long, "")


def test_runs_lua(iv, folder):
    """iv waits for what scripts wait for, and a script may take its time."""
    (folder / "a.txt").write_text("one\ntwo\n")
    (folder / "s.lua").write_text("""
        print(iv.run({ "cat", "a.txt" }).output .. iv.api.buffer():line(2))
        local number = 0
        while number < 1e8 do number = number + 1 end
        iv.api.buffer():replace(0, 3, "three")
    """)
    assert run(iv, folder, "-l", "s.lua", "-c", "w", "a.txt") == (0, b"one\ntwo\ntwo\n", "Saved a.txt.\n")
    assert (folder / "a.txt").read_text() == "three\ntwo\n"
    assert run(iv, folder, "-l", "-", text=b"print('here') error('bad', 0)") == (1, b"here\n", "bad\n")
    assert run(iv, folder, "-l", "-", "-k", "x", text=b"print(iv.key())") == (0, b"x\n", "")
    code, _, said = run(iv, folder, "-l", "-", text=b"iv.key()")
    assert code == 1 and "waits for a key" in said, said


def test_waits_for_programs_and_structure(iv, folder):
    """`:%!` runs a program, and `daf` asks another thread what a function is."""
    (folder / "a.go").write_text("package a\n\nfunc b() {\n}\n\nfunc a() {\nx()\n}\n")
    assert run(iv, folder, "-k", "ggjjdaf", "-k", "gg=G", "-c", "w", "a.go") == (0, b"", "Saved a.go.\n")
    assert (folder / "a.go").read_text() == "package a\n\n\nfunc a() {\n\tx()\n}\n"
    assert run(iv, folder, "-c", "%!sleep 0.1; sort -r", "-", text=b"a\nb\n") == (0, b"b\na\n", "")
    code, _, said = run(iv, folder, "-c", "!seq 30; exit 3")
    assert code == 1 and "\n30\n" in said and "code 3" in said, said


def test_uses_your_settings_unless_it_should_not(iv, folder):
    write_settings(folder, 'iv.command("hey", function(name) print("hey " .. name) end) iv.keymap.set("n", "X", ":hey key<CR>")')
    assert run(iv, folder, "-c", "hey you", "-k", "X") == (0, b"hey you\nhey key\n", "")
    code, _, said = run(iv, folder, "--clean", "-c", "hey you")
    assert code == 1 and "no command hey" in said, said
    write_settings(folder, "iv.opt.nmuber = true")
    (folder / "a.txt").write_text("old\n")
    code, _, said = run(iv, folder, "-k", "x", "-c", "w", "a.txt")
    assert code == 1 and "init.lua:1: There is no option nmuber." in said, said
    assert (folder / "a.txt").read_text() == "old\n"
    write_settings(folder, "")
    # Settings of a project that nobody has allowed are no mistake.
    (folder / ".iv.lua").write_text("print('from the project')")
    code, output, said = run(iv, folder)
    assert (code, output) == (0, b"") and ":trust" in said, said


def test_saves_when_scripts_are_done(iv, folder):
    """Also if nothing comes after the step that saves."""
    write_settings(folder, """
        iv.on("before_save", function() iv.run({ "sleep", "0.1" }) iv.api.buffer():replace(0, 3, "new") end)
    """)
    for save in ["w", "wq"]:
        (folder / "a.txt").write_text("old\n")
        code, _, said = run(iv, folder, "-k", "A!", "-c", save, "a.txt")
        assert code == 0 and "Saved a.txt." in said, said
        assert (folder / "a.txt").read_text() == "new!\n"


def test_gets_and_updates_plugins(iv, folder):
    """A step can use a plugin that wasn't there when iv started."""
    address = make_plugin(folder, "comment")
    write_settings(folder, f'iv.pack.add("{address}", {{ keys = {{ "gc" }} }})')
    (folder / "a.js").write_text("one\n")
    assert run(iv, folder, "-k", "gcc", "-c", "w", "a.js") == (0, b"", "Got comment.\nSaved a.js.\n")
    assert (folder / "a.js").read_text() == "// one\n"

    repository = folder / "server/comment.git"
    (repository / "init.lua").write_text("require('comment') print('newer')\n")
    git(repository, "commit", "-qam", "Say something")
    assert run(iv, folder, "-c", "pluginupdate!") == (0, b"", "Got comment.\n")
    assert run(iv, folder, "-k", "gcc", "-c", "w", "a.js") == (0, b"newer\n", "Saved a.js.\n")
    assert (folder / "a.js").read_text() == "one\n"


def test_refuses_wrong_arguments_and_files(iv, folder):
    for arguments, expected in [
        (["-x"], "doesn't know -x"), (["-c"], "stand behind -c"), (["-l", "-", "-"], "Only one -"),
    ]:
        code, output, said = run(iv, folder, *arguments)
        assert (code, output) == (2, b"") and expected in said, said
    for arguments, expected in [(["-l", "no.lua"], "no.lua"), (["."], "it is a folder")]:
        code, output, said = run(iv, folder, *arguments)
        assert (code, output) == (1, b"") and expected in said, said
