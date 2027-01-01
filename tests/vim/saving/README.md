# The same files as Neovim

What is in a file after saving, above all at the end of its last line. Real Neovim tells us, and iv has to leave the same.

- `cases.txt`: the cases. Each line has keys, pressed on the last `file:` with the last `set:`. `none` means that there is
  no file yet.
- `expected.jsonl`: the same cases, with what Neovim left in `file`, and in `copy` if the keys make one. `judge.sh` writes
  it. Commit it, because the test reads only that.
- `tests/whole/saving.py` plays them in iv.

To add cases, write them into `cases.txt`, and then:

```
tests/vim/saving/judge.sh
python3 tests/whole/run.py target/iv saving
```

## Different on purpose

None of these are in the cases.

- After typing a word in a new file and deleting its letters with `D` or `x`, iv saves an empty file. Neovim saves one empty
  line.
