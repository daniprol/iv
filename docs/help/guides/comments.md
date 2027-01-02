<!-- search: comment out, uncomment, toggle comment, commentstring, commentary, continue comment, next line, formatoptions, stop automatic comments, Comment.nvim, mini.comment, gc, gcc -->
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

## The next line

After a comment, `Enter` and `o` start the next line with `//` too, and after `/**` with ` * `. Then `/` as the first key makes ` */` of it. If the next line is no comment, `Ctrl-U` takes the sign away.

iv does this where Neovim does, and in Blood. In Python, Go and Markdown, for example, you get an ordinary line. To have that everywhere:

```lua
iv.opt.formatoptions = ""
```

With `"r"`, only `Enter` goes on with the comment, and with `"o"` only `o` and `O`.

[Long lines](small-changes.md) that break by themselves always get the sign.
