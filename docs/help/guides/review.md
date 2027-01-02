<!-- search: gitreview, :gitreview, review, review changes, code review, git add -p, git add --patch, git diff, all changes, project diff, diffview, diffview.nvim, neogit, fugitive, lazygit, agent, agents, claude, claude code, codex, what changed, before a commit, commit, staged, unstaged, untracked, new files, hunks -->
# Reviewing changes before a commit

`:gitreview` shows everything in the project that you haven't staged yet as one text. Read it before you commit, or after a coding agent has worked on your files.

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
| `:gitstage` | Keeps the change at the cursor, for the next commit. It leaves the review |
| `do` | Takes it back, as in Neovim. It leaves the review too, and `u` brings it back. `:gitrestore` does the same |
| `:gitstage!` and `:gitrestore!` | The same for all changes in the file |
| `:gitpreview` | Shows all the old lines, if there are more than fit |
| `Enter` | Goes to the file. `Ctrl-O` comes back |
| `:w` | Saves all files that you have changed here |
| `:q` | Closes the review. You can go on later, because Git remembers what is staged |

After each change, the cursor is at the next one. When nothing is left, everything that you want is staged, and `:!git commit` does the rest.

You can repair a line on the way, with all keys that you know. A change that you edit stays there until you stage it.

`:gitstage` is long for something that you do often. [Choose a key for it](git.md#work-with-changes).

## New, deleted and other files

- A new file is one change. `:gitstage` stages all of it, as it is on the disk, so save it first. To get rid of it, delete it in the [tree of files](file-tree.md).
- A deleted file has only its name at the top. `:!git add FILE` agrees to that. `:!git restore FILE` brings it back, and `:gitreview` looks again.
- Files that aren't text, and those with a conflict, have only their name at the top too.

## While others work

When an agent or another program writes a file of the review, the text follows at once. For files that weren't in it yet, type `:gitreview` again. That also works while it is open.

What you commit or stage in another terminal leaves the review within a second.

## What it doesn't show

- What is staged already. `git diff --staged` in a [terminal window](terminal.md) shows that, and `git restore --staged FILE` takes it back.
- Files outside the folder that iv works in, if that is only a part of the repository.
- New permissions of a file, without another text.

See also: [Git signs](git.md), [Editing many files at once](many-files.md), [Driving iv from another program](ctl.md)
