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

[The status page](git-status.md) shows the changes of all files: `Space g g`.

## Work with changes

Press `Space`, then `g`, and wait a moment: iv shows every key for Git. Those in this table begin with `Space g`.

| Keys | Command | What it does |
|:--|:--|:--|
| `]c` and `[c` | `:gitnext`, `:gitprevious` | Goes to the next change, or the previous one |
| `Space g v` | `:gitpreview` | Shows the old and the new lines in a box. The next key closes it |
| `Space g s` | `:gitstage` | Stages the change at the cursor, for the next commit |
| `Space g u` | `:gitunstage` | Takes the whole file out of the next commit again |
| `Space g x` | `:gitrestore` | Throws the change at the cursor away. `u` brings it back |
| | `:gitstage!` and `:gitrestore!` | The same for all changes in the file |
| `Space g B` | `:gitblame` | Shows the commit that this line comes from, with its message |
| `Space g t` | `:gitcolumns` | Shows the staged version of the file left of it, [side by side](compare.md). Again closes that |
| `Space g d` | `:gitreview` | Shows the changes of all files [as one text](review.md), where the same keys work |
| `Space g g` | `:gitstatus` | Shows [all changed files](git-status.md), and what goes into the next commit |
| `Space g n` | `:gitnote` | Writes [a note](notes.md) on this line, for a coding agent |
| `Space g D` | `:gitcompare` | [Compares](history.md) your files with a branch or commit that you choose |
| `Space g l` | `:gitlog` | Lists the commits that have changed this file, or [the selected lines](history.md#find-out-how-something-became-what-it-is) |
| `Space g r` | `:gitmenu rebase` | Opens a menu for [changing commits](rebase.md) that you have made |
| `Space g c c` | `:gitcommit` | [Commits](commit.md) what is staged |
| `Space g p p` | `:gitpush` | [Pushes](push.md) this branch to its server |
| `Space g F p` | `:gitpull` | [Pulls](push.md#pulling) what others have pushed |
| `Space g b b` | `:gitswitch` | Goes to [another branch](branches.md) |
| `Space g z z` | `:gitstash` | Puts all changes away [for later](branches.md#stashes) |

**Only some lines of a change:** select them with `V`, then press `Space g s` or `Space g x`. Without a selection, it is always the whole change.

**Side by side:** the staged version follows when you stage something, so what is left to do gets less. Nobody can change it, but you can copy from it. `do` takes the old lines back into your file, and `]c` goes on.

If Git doesn't know the file yet, `Space g s` adds all of it, as `git add` does. You can stage a change before you save. Git then has your change, and the file doesn't, until you type `:w`.

`Space` is the [leader key](settings.md). With another leader, these keys start with that one. To use other keys, give the commands your own:

```lua
iv.keymap.set("n", "<leader>hs", function() iv.cmd("gitstage") end, { desc = "Stage this change" })
iv.keymap.set("x", "<leader>hs", function() iv.cmd("gitstage") end, { desc = "Stage the selected lines" })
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
- There is [a conflict](conflicts.md) in the file that isn't solved.
- You opened the file through a link from a folder outside the repository.
- The file is neither UTF-8 nor ASCII.
- Git is missing, or older than version 2.31.

When you commit or stage somewhere else, the signs follow within a second.

See also: [What has changed: the status of Git](git-status.md), [Reviewing changes before a commit](review.md), [Comparing branches, and history](history.md), [Committing](commit.md), [Opening and saving files](files.md)
