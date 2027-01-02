<!-- search: git branch, git switch, git checkout, git merge, git stash, branch, switch, checkout, new branch, create branch, rename branch, delete branch, remote branch, track, merge, stash, stash pop, stash apply, stash drop, autostash, put away, shelve, wip, detached head, lazygit, telescope git_branches -->
# Branches and stashes

Press `b b` on [the page of Git](git-status.md) and choose a branch to go there. In a text, it's `Space g b b`. Branches that are only on a server are in the list too, and choosing one makes yours, which follows it.

## Branches

`b` opens a menu:

| Key | What it does |
|:--|:--|
| `b` | Goes to another branch |
| `n` | Starts a new one here. What you haven't committed comes along |
| `m` | Merges another branch into this one |
| `r` | Gives this one another name |
| `d` | Deletes the ones that you choose |

Names can't have spaces, so `fix the login` becomes `fix-the-login`.

**The page lists your branches at the bottom.** With the cursor on one, `Enter` opens the same menu for that one, where you can also compare it with your files, or start a new one from it. With the cursor on a commit, `b f` starts a branch there.

**If your changes are in the way** of the branch where you want to go, iv names the files and offers two ways out: `z` puts your changes into a stash, and `a` takes them along. If they don't fit there, you get [conflicts](conflicts.md) to solve.

**Deleting needs no question,** because `U` brings the branch back, also with commits that are nowhere else. `x` on a branch does it too. The one exception is `D`, which also deletes the branch on the server. That asks, because nobody can undo it there.

A merge can be undone with `U` as well.

## Stashes

A stash puts your changes away, so that the files are as in the last commit. Later you bring them back, here or on another branch. `z` opens a menu:

| Key | What it does |
|:--|:--|
| `z` | Puts all changes away, also new files |
| `n` | The same, with a name that you type |
| `f` | Only the files at the cursor, or those that you have selected. Only on the page |
| `s` | Only what is staged. This needs Git 2.35 |
| `u` | Only what isn't staged |
| `p` | Brings the last one back, and deletes the stash |
| `a` | Brings it back, and keeps the stash |
| `d` | Deletes it |

With the cursor on a stash of the page, `p`, `a` and `d` are for that one, and `b` makes a branch from it. `Enter` shows what is in it, and `x` deletes it. `U` brings a deleted stash back.

If a stash doesn't fit any more, you get conflicts, and the stash stays until you delete it.

## Commands

| Command | What it does |
|:--|:--|
| `:gitswitch` | Lists branches to go to. `:gitswitch main` goes there at once |
| `:gitbranch new fix/login` | Starts a branch. `:gitbranch from main fix/login` starts it at another one |
| `:gitbranch rename old new` | Gives it another name |
| `:gitbranch delete old` | Deletes one or several. `everywhere` after one name also deletes it on the server |
| `:gitmerge fix/login` | Merges it into this branch |
| `:gitstash` | Puts all changes away. `name`, `staged` and `unstaged` can come after it |
| `:gitstash pop` | Brings the last one back. `apply` keeps the stash, and `drop` deletes it |

See also: [What has changed: the status of Git](git-status.md), [Pushing and pulling](push.md), [Comparing branches, and history](history.md)
