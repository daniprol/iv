"""Only for an experiment: how long each step of one test takes."""
import faulthandler, sys, time, tempfile, functools
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests/whole")]
if sys.platform == "win32":
    Path.write_text = functools.partialmethod(Path.write_text, newline="\n")
import files, session
START = time.perf_counter()
def timed(name):
    old = getattr(session.Session, name)
    def new(*a, **k):
        t = time.perf_counter()
        try:
            return old(*a, **k)
        finally:
            print(f"  {t - START:6.2f} {name} {a[1:2] if name == 'wait_for' else ''} {time.perf_counter() - t:.2f}", file=sys.stderr, flush=True)
    setattr(session.Session, name, new)
for name in ["__init__", "wait_for", "exit_code", "crash", "close_terminal", "type"]:
    timed(name)
faulthandler.dump_traceback_later(50, exit=True)
with tempfile.TemporaryDirectory() as folder:
    files.test_brings_text_back_after_a_crash(sys.argv[1], Path(folder))
print("done", round(time.perf_counter() - START, 1), file=sys.stderr)
