import re, subprocess, tempfile, os, pathlib
text = pathlib.Path("plugins/git_tools/undo_script.blood").read_text(encoding="utf-8")
script = re.search(r'r#"(.*?)"#', text, re.S)[1]
def run(*a, cwd=None, input=None):
    p = subprocess.run(a, cwd=cwd, input=input, capture_output=True)
    print("==", [x[:60] for x in a], p.returncode, "\nOUT", p.stdout.decode(errors="replace")[-600:], "\nERR", p.stderr.decode(errors="replace")[-900:], flush=True)
    return p
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    run("where", "git")
    run("git", "config", "--show-origin", "--list")
    run("git", "init", "-q", "-b", "main", cwd=d)
    run("git", "config", "user.name", "A", cwd=d); run("git", "config", "user.email", "a@b", cwd=d)
    pathlib.Path(d, "a.txt").write_bytes(b"one\n"); pathlib.Path(d, "b.txt").write_bytes(b"new\n")
    run("git", "add", "a.txt", cwd=d); run("git", "commit", "-qm", "x", cwd=d)
    pathlib.Path(d, "a.txt").write_bytes(b"two\n")
    run("git", "-c", "alias.iv=!echo hello; echo \"$1\" '$2'; which sed awk xargs find comm tail git; echo", "iv", "x", cwd=d)
    for args, data in [(["undo"], b""), (["throw_away", "Words here", "6"], b"a.txt\0b.txt\0"), (["undo"], b"")]:
        run("git", "-C", d, "-c", f"alias.iv=!{script} iv", "iv", *args, input=data)
        run("git", "status", "--porcelain", cwd=d)
    run("git", "-C", d, "-c", "alias.iv=!set -x\n" + script + " iv", "iv", "throw_away", "Words", "6", input=b"a.txt\0b.txt\0")
