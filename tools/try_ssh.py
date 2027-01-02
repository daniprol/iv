"""Why does sshd close the connection on macOS?"""
import subprocess, sys, tempfile, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import other_computer
for ci in ["", "true"]:
    os.environ["CI"] = ci
    plain = other_computer.server_command() or "/usr/sbin/sshd"
    print("=====", plain, flush=True)
    original = other_computer.server_command
    other_computer.server_command = lambda: plain + " -ddd -e"
    computer = other_computer.OtherComputer(Path(tempfile.mkdtemp()) / "x", None, True)
    other_computer.server_command = original
    result = subprocess.run([computer.line.parent / "bin/ssh", "web", "echo hi $HOME; pwd; id"], capture_output=True, text=True, timeout=30)
    print(result.returncode, result.stdout)
    print("\n".join(result.stderr.splitlines()[-45:]), flush=True)
