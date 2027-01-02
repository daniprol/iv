"""Another computer, for tests of `iv ssh://web/file`. It's a folder with files and programs of its own, behind a program `ssh`.

There are two kinds of `ssh`. One only starts the shell, so the tests run everywhere. The other is the real one, with a real server.
Both send everything through a line that can be slow, or break."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

LINE = Path(__file__).with_name("slow_line.py")


def server_command():
    """How to start the server of OpenSSH. None if this computer can't."""
    server = shutil.which("sshd", path="/usr/sbin:/usr/local/sbin")
    if not server or not shutil.which("ssh"):
        return None
    if sys.platform == "darwin" and os.getuid() != 0:
        # On macOS, sshd writes down who logs in, which only root may do. Without that, it ends the connection. GitHub's Macs give us
        # root without a password. We don't try that on the Mac of a person.
        return f"/usr/bin/sudo -n {server}" if os.environ.get("CI") else None
    return server


class OtherComputer:
    """`folder` has everything: the files of the other computer are in `home`. `program` is the iv that is installed there, if one is."""

    def __init__(self, folder, program=None, is_real=False):
        self.home = folder / "home"
        self.line = folder / "line"
        self.here = folder / "here"
        for new in [self.home, self.line, self.here, folder / "bin"]:
            new.mkdir(parents=True)
        # Not as a link, because the tests of installing ask what is there.
        if program:
            (self.home / ".local/bin").mkdir(parents=True)
            shutil.copy(program, self.home / ".local/bin/iv")
        script = self._real_ssh(folder) if is_real else self._simple_ssh()
        ssh = folder / "bin/ssh"
        ssh.write_text(f'#!/bin/sh\necho "$*" >>"{self.line}/calls"\n{script}\n')
        ssh.chmod(0o755)
        # For a `Session`. The PATH there has no iv, whatever this computer has.
        self.variables = {"PATH": f"{folder}/bin:{os.environ['PATH']}"}

    def _simple_ssh(self):
        """The command for the other computer is the last argument."""
        return (
            f'for command; do :; done\nexport HOME="{self.home}" PATH=/usr/bin:/bin:/usr/local/bin\n'
            'unset XDG_CONFIG_HOME XDG_STATE_HOME XDG_DATA_HOME XDG_CACHE_HOME\n'
            f'cd "$HOME"\nexec "{sys.executable}" "{LINE}" "{self.line}" sh -c "$command"'
        )

    def _real_ssh(self, folder):
        keys = folder / "keys"
        keys.mkdir(mode=0o700)
        for name in ["server", "user"]:
            subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", keys / name], check=True)
        # `-i` serves one connection over its input and output, so it needs no port.
        server = keys / "sshd_config"
        server.write_text(
            f"HostKey {keys}/server\nAuthorizedKeysFile {keys}/user.pub\nStrictModes no\nUsePAM no\nPidFile none\n"
            f"SetEnv HOME={self.home}\n"
        )
        known = keys / "known_hosts"
        known.write_text(f"web {(keys / 'server.pub').read_text()}")
        client = keys / "ssh_config"
        client.write_text(
            f"Host web\n  IdentityFile {keys}/user\n  IdentitiesOnly yes\n  UserKnownHostsFile {known}\n"
            f"  ProxyCommand {sys.executable} {LINE} {self.line} {server_command()} -i -f {server}\n"
        )
        return f'exec {shutil.which("ssh")} -F "{client}" "$@"'

    def delay(self, seconds):
        """How long everything takes from now on, in each direction."""
        (self.line / "delay").write_text(str(seconds))

    def cut(self, problem="ssh: connect to host web port 22: Connection refused"):
        """Breaks the connection. Nobody can connect until `repair`. They hear of the problem instead."""
        # In one step, because the line may look in between.
        (self.line / "new").write_text(f"{problem}\n")
        (self.line / "new").rename(self.line / "cut")

    def repair(self):
        (self.line / "cut").unlink()

    def freeze(self):
        """From now on, nothing arrives any more, and nobody says so. That's what happens when a laptop leaves the network."""
        (self.line / "frozen").touch()

    def calls(self):
        """The arguments of each ssh that iv has started."""
        return (self.line / "calls").read_text().splitlines()
