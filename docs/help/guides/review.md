<!-- search: gitreview, :gitreview, review, review changes, code review, git add -p, git add --patch, git diff, all changes, project diff, diffview, diffview.nvim, side by side, side-by-side, split view, unified view, two columns, neogit, fugitive, lazygit, agent, agents, claude, claude code, codex, what changed, before a commit, commit, staged, unstaged, untracked, new files, hunks -->
# Reviewing changes before a commit

`Space g d`, or `:gitreview`, shows everything in the project that you haven't staged yet as one text. Read it before you commit, or after a coding agent has worked on your files.

```text
─ notes.txt  new ──────────────────────────────────────
   1  Ask Ada about the taxes.
─ src/cart.ts ─────────────────────────────────────────
  11  const items = load()
   -  let total = 0
  12  let total = tax(items)
  13  print(total)
```

The red lines with a `-` are the old ones. They are only there to read: the cursor doesn't go there, and `y` doesn't copy them. Everything else is the text of your files, and you can change it. In a line that has only changed a little, the new words stand out.

## Work through the changes

| You type | iv |
|:--|:--|
| `]c` and `[c` | Goes to the next change, or the previous one, also in the next file |
| `Space g s` or `:gitstage` | Stages the change at the cursor, for the next commit. It leaves the review |
| `V`, then `Space g s` | Stages only the lines that you have selected |
| `do` | Takes it back, as in Neovim. It leaves the review too, and `u` brings it back. `Space g x` does the same, also with selected lines |
| `:gitstage!` and `:gitrestore!` | The same for all changes in the file |
| `Space g v` or `:gitpreview` | Shows all the old lines, if there are more than fit |
| `Space g n` or `:gitnote` | Writes [a note](notes.md) on the line, for a coding agent. `Space g a` gives it all of them |
| `Enter` | Goes to the file. `Ctrl-O` comes back |
| `:w` | Saves all files that you have changed here |
| `:q` | Closes the review. You can go on later, because Git remembers what is staged |

After each change, the cursor is at the next one. When nothing is left, everything that you want is staged, and `Space g c c` [commits it](commit.md).

You can repair a line on the way, with all keys that you know. A change that you edit stays there until you stage it.

## Old and new lines side by side

In a window with at least 160 columns, the old lines stand in a second column at the left:

```text
─ src/cart.ts ──────────────────│─ src/cart.ts ──────────────────
 11  const items = load()       │ 11  const items = load()
-12  let total = 0              │+12  let total = tax(items)
 13  print(total)               │ 13  print(total)
```

`Space g t`, or `:gitcolumns`, changes between one column and two, in a window of any width. iv remembers what you have chosen until you close it.

Both columns scroll and fold together. The right one is the text of your files, and all keys work there as in one column. The left one can only be read, and you can copy from it. If you press a key for a change there, such as `do` or `Space g s`, it counts for the lines next to it. `:q` in the left column closes only that one.

## New, deleted and other files

- A new file is one change. `:gitstage` stages all of it, as it is on the disk, so save it first. To get rid of it, delete it in the [tree of files](file-tree.md).
- A deleted file has only its name at the top. `:!git add FILE` agrees to that. `:!git restore FILE` brings it back, and `:gitreview` looks again.
- Files that aren't text, and those with [a conflict](conflicts.md), have only their name at the top too.

## While others work

When an agent or another program writes a file of the review, the text follows at once. For files that weren't in it yet, type `:gitreview` again. That also works while it is open.

What you commit or stage in another terminal leaves the review within a second.

## What it doesn't show

- What is staged already. `:gitreview staged` shows that, and `u` takes a change out again.
- What is committed already. `:gitreview main` shows [everything that your branch has changed](history.md).
- Files outside the folder that iv works in, if that is only a part of the repository. In a file from elsewhere, such as another [worktree](worktrees.md), `:gitreview` shows all changes of its repository.
- New permissions of a file, without another text.

See also: [Comparing branches, and history](history.md), [Committing](commit.md), [Comparing two texts side by side](compare.md), [Notes for a coding agent](notes.md), [Worktrees: several agents at once](worktrees.md), [Git signs](git.md), [Editing many files at once](many-files.md), [Driving iv from another program](ctl.md)
