import sys, signal, pathlib, tempfile, time, subprocess, os
root = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root / "tools"), str(root / "tests/whole")]
from session import Session
signal.signal(signal.SIGTSTP, signal.SIG_DFL)
iv = str(root / "target/iv")
plain = f"{sys.executable} -c \"import os,signal;print('some text',flush=True);input() if 0 else None;__import__('time').sleep(.3);os.kill(0,signal.SIGTSTP);print('again',flush=True);input()\""
print(subprocess.run("ls -l /bin/sh /private/var/select/sh; /bin/sh --version; sw_vers", shell=True, capture_output=True, text=True).stdout)
for shell in ["/bin/sh", "/bin/bash", "/bin/zsh", "/bin/dash"]:
    if not os.path.exists(shell): continue
    for name, line in [("python", plain), ("iv", f"{iv} a.txt"), ("iv clean", f"{iv} --clean a.txt"), ("pipe", f"echo some text | {iv}")]:
        f = pathlib.Path(tempfile.mkdtemp()); (f / "a.txt").write_text("some text")
        s = Session(shell, ["-c", "set -m; " + line + "; echo back; read answer; fg >/dev/null; echo end"], f)
        try:
            s.wait_for("some text"); time.sleep(.5)
            if name != "python": s.type("\x1a")
            s.wait_for("back", 4); print(shell, name, "ok", flush=True)
        except AssertionError:
            print(shell, name, "FAILED", flush=True)
            print(subprocess.run("ps -axo pid,ppid,pgid,tpgid,stat,command | grep -v 'grep\\|ps -ax' | grep 'target/iv\\|some text\\|git'|cut -c1-160", shell=True, capture_output=True, text=True).stdout)
            print(repr(s.last_output[-400:]), flush=True)
            if "iv" in name:
                pid = subprocess.run(["pgrep", "-f", "target/iv"], capture_output=True, text=True).stdout.split()
                for p in pid[-1:]:
                    if sys.platform == "darwin": print(subprocess.run(["sudo", "sample", p, "1"], capture_output=True, text=True).stdout[:5000])
        for p in subprocess.run(["pgrep", "-f", "target/iv"], capture_output=True, text=True).stdout.split():
            if int(p) != os.getpid(): 
                try: os.kill(int(p), 9)
                except OSError: pass
