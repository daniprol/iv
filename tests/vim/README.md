# The same keys in Neovim and in iv

Nobody has to remember what `c2w` does on the last word of a line: real Neovim tells us.

- `cases/*.txt` has the keys. Each line is a case. `text:` and `set:` lines say on which text, and with which options,
  the cases below them start. The cursor starts at the first character.
- `judge.sh` plays them in Neovim, and writes what it did to `expected/*.jsonl`: the text, the cursor, the mode and the
  registers. `tools/install_neovim.sh` downloads the right version. Commit these files, because the tests only read them.
- `cases_tests.blood` plays them in iv, with and without a newline at the end of the text, and compares.

To add cases, write them into a file of `cases`, and then:

```
tests/vim/judge.sh words          # Only the file words.txt. Without a name, all of them.
blood test -k "same as Neovim" --show-output
```

## Where iv is different on purpose

These have no cases here. Tests in `vim/` check them.

- A mark moves along if somebody types before it in the same line. In Neovim it stays in its column.
- The register `.` has the text that was typed, and no keys such as Backspace.
- `Ctrl-T` with the cursor inside the indentation only indents the line. Neovim also splits a tab there.
- After an undo of lines that broke by themselves (`textwidth`), the cursor is where it was before the change.
