"""Installs, updates and deletes iv as a person would, from downloads in a folder on this computer."""

import hashlib
import os
import platform
import pty
import select
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

PROJECT = Path(__file__).parents[2]
INSTALLER = PROJECT / "install.sh"
SYSTEM = {"Linux x86_64": "linux-x86_64", "Linux aarch64": "linux-arm64", "Darwin arm64": "macos-arm64"}[
    f"{platform.system()} {platform.machine()}"
]


class Computer:
    """A home folder, and a folder with downloads that stands for the releases on GitHub."""

    def __init__(self, folder, shell="/bin/zsh"):
        # Without links, as the installer writes its paths. On macOS the folder for temporary files is a link.
        folder = folder.resolve()
        self.home = folder / "home"
        self.home.mkdir()
        self.downloads = folder / "downloads"
        self.downloads.mkdir()
        self.program = self.home / ".local/bin/iv"
        # No variables with folders, so that the tests see the ones that most people have.
        self.environment = {
            "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "LANG": "C.UTF-8", "HOME": str(self.home), "SHELL": shell,
            # No desktop here, even if there is one on this computer.
            "XDG_DATA_DIRS": str(folder / "nothing"),
            "IV_DOWNLOADS": self.downloads.as_uri(),
        }

    def release(self, version, program, with_app=False, window=None):
        """Makes `program` the newest version. It is a path, or the text of a script.

        For a Mac there is an app too, and for Linux the program `window` with its entry for the menu."""
        bin_folder = self.downloads / version / "bin"
        bin_folder.mkdir(parents=True)
        if isinstance(program, Path):
            shutil.copy(program, bin_folder / "iv")
        else:
            (bin_folder / "iv").write_text(program)
        (bin_folder / "iv").chmod(0o755)
        share = self.downloads / version / "share"
        if window:
            (bin_folder / "iv-window").write_text(window)
            (bin_folder / "iv-window").chmod(0o755)
            (share / "applications").mkdir(parents=True)
            shutil.copy(PROJECT / "app_window/iv.desktop", share / "applications")
            (share / "icons/hicolor/scalable/apps").mkdir(parents=True)
            shutil.copy(PROJECT / "art/icon.svg", share / "icons/hicolor/scalable/apps/iv.svg")
        name = f"iv-{version}-{SYSTEM}.tar.gz"
        with tarfile.open(self.downloads / name, "w:gz") as archive:
            archive.add(bin_folder, "bin")
            if window:
                archive.add(share, "share")
            if with_app:
                app = self.downloads / version / "iv.app/Contents"
                app.mkdir(parents=True)
                (app / version).write_text("the version is the name of this file")
                archive.add(app.parent, "iv.app")
        checksum = hashlib.sha256((self.downloads / name).read_bytes()).hexdigest()
        (self.downloads / "checksums.txt").write_text(f"{'0' * 64}  iv-{version}-other.tar.gz\n{checksum}  {name}\n")
        shutil.copy(INSTALLER, self.downloads / "install.sh")

    def run(self, *command, answers=None):
        """Runs a command, and types an answer at each question. Without `answers` there is no terminal at all.

        Gives back the exit code, and everything that was on the screen."""
        if answers is None:
            result = subprocess.run(
                command, env=self.environment, cwd=self.home, text=True, timeout=30, start_new_session=True,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            return result.returncode, result.stdout
        answers = list(answers)
        process, terminal = pty.fork()
        if process == 0:
            try:
                os.chdir(self.home)
                os.execvpe(command[0], command, self.environment)
            finally:
                os._exit(127)
        output, seen, end = "", 0, time.monotonic() + 30
        while time.monotonic() < end and select.select([terminal], [], [], end - time.monotonic())[0]:
            try:
                new = os.read(terminal, 10_000)
            except OSError:
                new = b""
            if not new:
                break
            output += new.decode(errors="replace").replace("\r\n", "\n")
            if answers and output[seen:].endswith(("[Y/n] ", "[y/N] ")):
                seen = len(output)
                os.write(terminal, f"{answers.pop(0)}\n".encode())
        else:
            raise AssertionError(f"It doesn't end. So far:\n{output}")
        os.close(terminal)
        code = os.waitstatus_to_exitcode(os.waitpid(process, 0)[1])
        assert not answers, f"It never asked for {answers}:\n{output}"
        return code, output

    def install(self, *options, answers=None):
        # As with curl: the script comes through the standard input.
        return self.run("sh", "-c", 'cat "$0" | sh -s -- "$@"', str(INSTALLER), *options, answers=answers)

    def files(self):
        return sorted(str(path.relative_to(self.home)) for path in self.home.rglob("*") if path.is_file())


def version_of(iv):
    return subprocess.run([iv, "--version"], capture_output=True, text=True, check=True).stdout.split()[1]


def fake(version):
    """A program that only knows its version."""
    return f"#!/bin/sh\necho iv {version}\n"


def test_installs_after_a_yes(iv, folder):
    computer = Computer(folder)
    computer.release(version_of(iv), Path(iv))
    code, output = computer.install(answers=["", "y"])
    assert code == 0, output
    assert f"Install iv {version_of(iv)} in {computer.program.parent}?" in output
    assert version_of(computer.program) == version_of(iv)
    assert computer.files() == [".local/bin/iv", ".local/share/iv/installed-files", ".zshrc"]
    assert (computer.home / ".zshrc").read_text() == f'\n# For iv\nexport PATH="{computer.program.parent}:$PATH"\n'


def test_shows_the_logo_once(_iv, folder):
    """When iv is new here, and not at each update. In colour only on a terminal."""
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    _, on_a_terminal = computer.install(answers=["n"])
    assert "\033[31m  ▄█▄" in on_a_terminal, on_a_terminal
    _, in_a_file = computer.install("--yes")
    assert (INSTALLER.parent / "art/logo.txt").read_text() in in_a_file and "\033" not in in_a_file, in_a_file
    computer.release("2.0.0", fake("2.0.0"))
    _, update = computer.install("--yes")
    assert "2.0.0 is installed" in update and "▄█▄" not in update, update


def test_installs_nothing_after_a_no(_iv, folder):
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    code, output = computer.install(answers=["n"])
    assert code == 1 and "Nothing was changed." in output, output
    assert computer.files() == []


def test_leaves_the_shell_alone_after_a_no(_iv, folder):
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    code, output = computer.install(answers=["y", "n"])
    assert code == 0 and f"add {computer.program.parent} to your PATH" in output, output
    assert ".zshrc" not in computer.files()


def test_needs_an_answer(_iv, folder):
    """Without a terminal nobody can say yes, so only `--yes` installs."""
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    code, output = computer.install()
    assert code == 1 and "Use --yes" in output, output
    assert computer.files() == []
    code, output = computer.install("--yes")
    assert code == 0, output
    assert computer.program.exists()


def test_refuses_a_damaged_download(_iv, folder):
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    (computer.downloads / f"iv-1.0.0-{SYSTEM}.tar.gz").write_bytes(b"something else")
    code, output = computer.install("--yes")
    assert code == 1 and "damaged" in output, output
    assert computer.files() == []


def test_keeps_the_old_version_if_the_new_one_does_not_start(_iv, folder):
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    computer.install("--yes")
    computer.release("2.0.0", "#!/bin/sh\nexit 1\n")
    code, output = computer.install("--yes")
    assert code == 1 and "doesn't run on this computer" in output, output
    assert version_of(computer.program) == "1.0.0"


def test_replaces_no_other_iv(_iv, folder):
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"))
    computer.program.parent.mkdir(parents=True)
    computer.program.write_text("mine")
    code, output = computer.install("--yes")
    assert code == 1 and "not from this installer" in output, output
    assert computer.program.read_text() == "mine"


def test_updates_itself_after_a_yes(iv, folder):
    computer = Computer(folder)
    computer.release(version_of(iv), Path(iv))
    computer.install("--yes", "--folder", str(computer.home / "my programs"))
    program = computer.home / "my programs/iv"
    code, output = computer.run(str(program), "update")
    assert code == 0 and "nothing newer" in output, output
    computer.release("999.0.0", fake("999.0.0"))
    code, output = computer.run(str(program), "update", answers=["n"])
    assert code == 1 and version_of(program) == version_of(iv), output
    code, output = computer.run(str(program), "update", answers=["y"])
    assert code == 0 and version_of(program) == "999.0.0", output


def test_says_why_it_cannot_update(iv, folder):
    computer = Computer(folder)
    code, output = computer.run(iv, "update")
    assert code == 2 and "didn't come from the installer" in output, output
    computer.release(version_of(iv), Path(iv))
    computer.install("--yes")
    (computer.downloads / "install.sh").unlink()
    code, output = computer.run(str(computer.program), "update")
    assert code == 2 and "Can't download" in output, output


def test_uninstalls_after_a_yes(iv, folder):
    """Settings and texts that weren't saved stay."""
    computer = Computer(folder, shell="/bin/unknown")
    computer.release(version_of(iv), Path(iv))
    computer.install("--yes")
    settings = computer.home / ".config/iv/init.lua"
    settings.parent.mkdir(parents=True)
    settings.write_text("iv.opt.number = true\n")
    code, output = computer.run(str(computer.program), "uninstall", answers=[""])
    assert code == 1 and "Nothing was deleted." in output, output
    assert computer.program.exists()
    code, output = computer.run(str(computer.program), "uninstall", answers=["y"])
    assert code == 0 and str(settings.parent) in output, output
    assert computer.files() == [".config/iv/init.lua"]


def test_replaces_and_deletes_the_app_of_a_mac(iv, folder):
    computer = Computer(folder, shell="/bin/unknown")
    computer.release("0.0.0", fake("0.0.0"), with_app=True)
    computer.install("--yes")
    assert "Applications/iv.app/Contents/0.0.0" in computer.files()
    computer.release(version_of(iv), Path(iv), with_app=True)
    computer.install("--yes")
    apps = [file for file in computer.files() if file.startswith("Applications")]
    assert apps == [f"Applications/iv.app/Contents/{version_of(iv)}"]
    code, output = computer.run(str(computer.program), "uninstall", "--yes")
    assert code == 0 and computer.files() == [], output
    assert not (computer.home / "Applications/iv.app").exists()


def test_replaces_no_other_app(_iv, folder):
    computer = Computer(folder)
    computer.release("1.0.0", fake("1.0.0"), with_app=True)
    other = computer.home / "Applications/iv.app"
    other.mkdir(parents=True)
    code, output = computer.install("--yes")
    assert code == 1 and "not from this installer" in output, output
    assert computer.files() == []


WINDOW_FILES = [
    ".local/bin/iv", ".local/bin/iv-window", ".local/share/applications/iv.desktop",
    ".local/share/icons/hicolor/scalable/apps/iv.svg", ".local/share/iv/installed-files",
]


def files_without_cache(computer):
    """Some computers make a list of all menu entries, `mimeinfo.cache`. It belongs to the desktop."""
    return [file for file in computer.files() if not file.endswith("mimeinfo.cache")]


def only_on_linux(test):
    """On a Mac the window is an app, and always comes along."""
    return test if platform.system() == "Linux" else lambda iv, folder: None


@only_on_linux
def test_brings_the_window_to_a_desktop(iv, folder):
    computer = Computer(folder, shell="/bin/unknown")
    sessions = folder / "shared/wayland-sessions"
    sessions.mkdir(parents=True)
    (sessions / "gnome.desktop").write_text("")
    computer.environment["XDG_DATA_DIRS"] = f"/nowhere:{folder / 'shared'}"
    computer.release(version_of(iv), Path(iv), window=fake(version_of(iv)))
    code, output = computer.install(answers=["y"])
    assert code == 0 and "also in a window for your desktop?" in output, output
    assert files_without_cache(computer) == WINDOW_FILES
    entry = (computer.home / ".local/share/applications/iv.desktop").read_text()
    assert f'\nExec="{computer.home}/.local/bin/iv-window" %f\n' in entry, entry
    assert f"\nIcon={computer.home}/.local/share/icons/hicolor/scalable/apps/iv.svg\n" in entry, entry
    code, output = computer.run(str(computer.program), "uninstall", "--yes")
    assert code == 0 and files_without_cache(computer) == [], output


@only_on_linux
def test_brings_no_window_to_a_server(_iv, folder):
    computer = Computer(folder, shell="/bin/unknown")
    computer.release("1.0.0", fake("1.0.0"), window=fake("1.0.0"))
    _, output = computer.install("--yes")
    assert computer.files() == [".local/bin/iv", ".local/share/iv/installed-files"], output


@only_on_linux
def test_an_update_keeps_the_choice_about_the_window(_iv, folder):
    computer = Computer(folder, shell="/bin/unknown")
    computer.environment["DISPLAY"] = ":0"
    computer.release("1.0.0", fake("1.0.0"), window=fake("1.0.0"))
    computer.install("--yes", "--no-window")
    computer.release("2.0.0", fake("2.0.0"), window=fake("2.0.0"))
    _, output = computer.install("--yes")
    assert "iv-window" not in str(computer.files()) and "--window" in output, output
    # Also without a newer version, and then it stays.
    computer.install("--yes", "--window")
    assert files_without_cache(computer) == WINDOW_FILES
    computer.release("3.0.0", fake("3.0.0"), window=fake("3.0.0"))
    computer.install("--yes")
    assert version_of(computer.home / ".local/bin/iv-window") == "3.0.0"


@only_on_linux
def test_installs_the_rest_if_the_window_does_not_start(_iv, folder):
    """For example on a system without the libraries that it needs."""
    computer = Computer(folder, shell="/bin/unknown")
    computer.release("1.0.0", fake("1.0.0"), window="#!/bin/sh\nexit 127\n")
    code, output = computer.install("--yes", "--window")
    assert code == 0 and "only get iv for the terminal" in output, output
    assert computer.files() == [".local/bin/iv", ".local/share/iv/installed-files"]


def test_uninstalls_only_what_the_installer_brought(iv, folder):
    computer = Computer(folder)
    code, output = computer.run(iv, "uninstall", "--yes")
    assert code == 2 and "didn't come from the installer" in output, output
    assert Path(iv).exists()
