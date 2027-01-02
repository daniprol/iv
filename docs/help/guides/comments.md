<!-- search: comment out, uncomment, toggle comment, disable code, commentstring, commentary, Comment.nvim, mini.comment, gc, gcc -->
# Comments

`gcc` makes a comment of the line, and the same keys make a normal line of it again.

| Keys | What they do |
|:--|:--|
| `gcc` | This line. `3gcc` takes three. |
| `gc` and a motion | All lines up to there: `gcip` for a paragraph, `gcaf` for a function, `gcG` for the rest of the file |
| `gc` on selected lines | All of them |
| `gcgc` | The whole comment around the cursor becomes code again |
| `dgc` | Deletes that comment. `gc` comes after every other key that waits for a motion too. |

If only some of the lines are comments already, all of them get a sign, and the same keys take exactly those away again.

iv knows how comments look from [the language of the file](colours.md). Files of other kinds get a `#`, which is right for most settings. `:filetype lua` says what it is if iv is wrong.

While you type a comment, [Enter and long lines](small-changes.md) go on with its signs.
