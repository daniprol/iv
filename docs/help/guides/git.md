<!-- search: gitsigns, signs, gutter, sign column, signcolumn, hunk, diff, stage, unstage, git add, blame, annotate, fugitive, vim-gitgutter, revert, reset, checkout, index, ]c, [c, green, red, bar, changed, lines -->
# Git signs

iv shows which lines you have changed since the last version in Git, next to those lines and while you type.

| Sign | Means |
|:--|:--|
| `┃` green | New lines |
| `┇` blue | Lines with another text |
| `▁` red | Lines below this one are gone |
| `▔` red | The first lines of the file are gone |

They compare your text with the version that is staged, as `git diff` does. So a change loses its sign when you stage it.

## Work with changes

| You type | iv |
|:--|:--|
| `]c` and `[c` | Goes to the next change, or the previous one |
| `:gitpreview` | Shows the old and the new lines in a box. The next key closes it |
| `:gitstage` | Stages the change at the cursor, for the next commit |
| `:gitrestore` | Takes the change at the cursor back. Undo with `u` if you didn't mean it |
| `:gitstage!` and `:gitrestore!` | The same for all changes in the file |
| `:gitblame` | Shows the commit that this line comes from, with its message |

[`:gitreview`](review.md) shows the changes of all files as one text, where the same commands work.

If Git doesn't know the file yet, `:gitstage` adds all of it, as `git add` does.

With several cursors, `:gitstage` and `:gitrestore` work on all changes that these touch. The same goes for selected lines, if you give the command a key for Visual mode.

You can stage a change before you save. Git then has your change, and the file doesn't, until you type `:w`.

Only `]c` and `[c` have keys from the start, which are those of Vim. Choose your own for the others:

```lua
iv.keymap.set("n", "<Space>hp", function() iv.cmd("gitpreview") end, { desc = "Show this change" })
iv.keymap.set("n", "<Space>hs", function() iv.cmd("gitstage") end, { desc = "Stage this change" })
iv.keymap.set("x", "<Space>hs", function() iv.cmd("gitstage") end, { desc = "Stage the selected changes" })
iv.keymap.set("n", "<Space>hr", function() iv.cmd("gitrestore") end, { desc = "Take this change back" })
iv.keymap.set("n", "<Space>hb", function() iv.cmd("gitblame") end, { desc = "Who wrote this line" })
```

## The column for signs

With line numbers, signs stand in front of them and need no room of their own. Without line numbers, a column for signs appears in files that Git knows.
The option `signcolumn` changes that:

```lua
iv.opt.signcolumn = "yes"
```

With `"yes"` the column is always there, and with `"no"` there are no signs.

## When there are no signs

- The file is new, and you haven't staged it yet.
- There is a conflict in the file that isn't solved.
- You opened the file through a link from a folder outside the repository.
- The file is neither UTF-8 nor ASCII.
- Git is missing, or older than version 2.31.

When you commit or stage somewhere else, the signs follow within a second.

See also: [Reviewing changes before a commit](review.md), [Opening and saving files](files.md)
