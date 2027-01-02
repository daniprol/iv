<!-- search: git status, :Git, fugitive, lazygit, neogit, magit, gitui, stage, unstage, git add, git reset, discard, throw away, checkout, clean, hunk, diff, branch, ahead, behind, log, stash list, rebase, git log, worktree, sidebar, source control, undo, abort, merge --abort, rebase --abort, fixup, no-verify -->
# What has changed: the status of Git

Press `Space g g` for a page with everything that is different since the last commit. From there you stage files or single lines, and commit, without knowing any commands of Git.

```text
 harbor  feat/refunds                                    1 to push   2 ahead of main

 ▼ Not staged  3 files
   ▶ docs/berths.md                                                   +2         ●
   ▼ src/api/bookings.ts                                              +1    −1   ●
     Line 12  export async function book(booking) {
        12    berth.taken = true
           -  await send(booking.boat)
        13 +  await send(booking.boat, receipt)
   ▶ src/lib/money.ts                                                            +

 ▼ Staged  1 file  goes into the next commit
   ▶ src/db/berths.ts                                                 +1    −1   ●

 ▼ Recent commits
   e6bc316  Send a receipt  ↑                                   Ada    3 hours ago

 s stage    u unstage    c commit    p push    x throw away    Tab show changes    ? all keys
```

The line at the bottom has the most important keys, and you can click them. `?` shows all. The signs at the right are those of the [file tree](file-tree.md), and the last line of the screen says in words what they mean.

## Keys

| Key | What it does |
|:--|:--|
| `s` | Stages the file, for the next commit |
| `u` | Takes it out of the next commit again |
| `x` | Throws its changes away, or deletes a branch or a stash. `U` brings them back |
| `Tab` | Shows what has changed in the file |
| `Enter` | Opens the file, shows [the commit](history.md) or the stash as one text, or says what to do with a branch |
| `c` | Opens a menu for [committing](commit.md): `c c` commits what is staged |
| `p` and `F` | Menus for [pushing and pulling](push.md): `p p` pushes, and `F p` pulls |
| `b` and `z` | Menus for [branches and stashes](branches.md): `b b` goes to another branch, and `z z` puts your changes away |
| `r` | Opens a menu for [changing commits](rebase.md): another order, another message, join or leave out |
| `]c` and `[c` | To the next file or change, and back |
| `d` | [Reviews](review.md) all changes as one text |
| `D` | [Compares](history.md) your files with a branch or a commit |
| `l` | Lists the commits that have changed this file. On any other line, it shows [all commits](history.md#see-all-commits-with-their-branches), with their branches |
| `w` | Shows the [worktrees](worktrees.md), and what there is to review in each |
| `N` and `a` | Lists your [notes for a coding agent](notes.md), and sends them |
| `e` | Shows the same page beside your code |
| `q` | Closes the page |

Everything else works as in a text: `j`, `G`, `/`, and the mouse. In a text, the same letters work after `Space g`.

**What a key is for** depends on where the cursor is:

- On a title such as "Not staged", it is for all files below it.
- On a file, it is for the whole file.
- On a line of a change, it is for that change. Select lines with `V`, and it is only for those.

The page follows by itself when you save a file, or when somebody else changes one, such as a coding agent.

## Beside your code

`Space g e` shows the files at the left edge, where the [file tree](file-tree.md) is. Two names above it say what is open, `Files` and `Git`. Click them, or press `gt` to change between them. `Space g e` again goes back to your code, and `e` closes the page.

## Nothing is lost

Before iv throws something away, it saves it. **`U` on the page, or `Space g U` in a text, undoes the last step.** Press it again for the step before that, up to 50 of them. It works for:

- files and lines that you have thrown away, also new files that Git doesn't know
- a merge or a rebase that you have stopped. It goes on where it was, with all conflicts that you had solved.
- a merge, a pull, and a branch that has another name now
- branches and stashes that you have deleted
- [a rebase](rebase.md), with all its steps at once

If a file has changed since then, iv says which one and does nothing. So it never undoes what somebody else has done in the meantime.

What was thrown away stays in the repository for at least two weeks. Later, Git may delete it when it tidies up. It isn't in any branch, and `git push` never sends it.

A push can't be taken back. So iv asks before it replaces or deletes something on a server.

To take back changes in a text, `u` is enough, as always. To undo a commit, there is nothing yet: `:terminal git reset --soft HEAD~1` does it.

## In the middle of a merge or a rebase

The first lines say what is under way, and how much is left. In a [rebase](rebase.md), they also show the commit at which Git has stopped, and what comes next:

```text
 Rebase of feat/refunds onto main  step 3 of 5   2 files with conflicts left
   now    pick    acf2ba7  Limit hours
   next   pick    673db20  Send a receipt
```

`Enter` on the first one goes to the next [conflict](conflicts.md). When all of them are solved, `C` goes on with the merge or the rebase. `A` stops it, and everything is as it was before it. If that was a mistake, `U` brings you back to where you were.

## Commands

| Command | What it does |
|:--|:--|
| `:gitstatus` | Shows the page. Typed again, it closes |
| `:gitstatus side` | Shows it beside your code |
| `:gitmenu commit` | Opens the menu for committing. The others are `push`, `pull`, `branch` and `stash` |
| `:gitundo` | Undoes the last step |
| `:gitcontinue` | Goes on with a merge, a rebase, a cherry-pick or a revert |
| `:gitabort` | Stops it |

See also: [Git signs](git.md), [Committing](commit.md), [Pushing and pulling](push.md), [Branches and stashes](branches.md), [Changing commits: rebase](rebase.md), [Reviewing changes before a commit](review.md), [Building your own page](own-page.md)
