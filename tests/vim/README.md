# The same keys in Neovim and in iv

Nobody has to remember what `c2w` does on the last word of a line: real Neovim tells us.

- `cases/*.txt` has the keys. Each line is a case. `text:` and `set:` lines say on which text, and with which options,
  the cases below them start. The cursor starts at the first character.
- `judge.sh` plays them in Neovim, and writes what it did to `expected/*.jsonl`: the text, the cursor, the mode and the
  registers. `tools/install_neovim.sh` downloads the right version. Commit these files, because the tests only read them.
- `cases_tests.blood` plays them in iv, with and without a newline at the end of the text, and compares.

[saving](saving/README.md) has cases about what is in a file after `:w`.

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
- After a selection made with `v` or `V`, `I` types at its start and `A` at its end. In Neovim 0.13, both go to other
  places: `I` to the start of the line, and `A` mostly before the last character.
- `r` and Enter on a selection puts newlines there. Neovim puts the control character of Enter into the text.
- `c` with nothing to delete, as in `ci(` on `()`, never touches the registers. In Neovim, that depends on the motion.
- `a(` in Visual mode stops at the outermost brackets. Neovim goes on with the next ones inside.
- `2.` after a change in Visual mode works on twice as much. Neovim often does nothing then.
- Undo after `i`, an arrow key and some text takes only that text back, and the cursor goes to it. In Neovim, it goes to
  where `i` was.
- A tab at the edge of the window ends there, and doesn't go on in the next row. So `gj` can land on another character
  in a line with tabs.
- `d9gk` with fewer than nine rows above deletes nothing, and the cursor stays too. In Neovim, it moves.
- The mark `.` is where the last change starts. In Neovim, it is somewhere else after `J` and `3rx`.
- In the line for a search, `Ctrl-R` puts a newline in as `\n`. Neovim puts the control character there.

`Ctrl-G` and `Ctrl-T` have no cases, because in Neovim they depend on how fast the keys come. What it does when somebody types slowly is in
`vim/search/search_tests.blood`.
