<!-- search: git rebase, interactive rebase, rebase -i, rebase --interactive, git rebase --onto, autosquash, squash, fixup, reword, edit commit, drop commit, reorder commits, join commits, combine commits, split commit, change history, rewrite history, rename commit, change commit message, old commit message, git rebase --continue, git rebase --skip, git rebase --abort, cherry-pick, git cherry-pick, git revert, take back a commit, undo a commit, clean up commits, move commits, lazygit, neogit, fugitive, magit, GitHub Desktop, gitrebase, gitpick, gitrevert -->
# Changing commits: rebase

Put your commits in order before others read them: join some, give one another message, or leave one out. Press `Space g r i`, or `:gitrebase`, for the commits of your branch.

```text
 Rebase  feat/refunds  5 commits, and then 3

 The oldest is at the top, and goes onto 3cc671a Count the berths

 ▶ pick    399f454  Add refunds                                    Ada, 2 days ago
 ▶ fixup   ╰ ddb056d  Forgot the tests                             Ada, 2 hours ago
 ▶ reword  acf2ba7  Limt hours                                     Ada, 2 days ago
 ▶ pick    673db20  Send a receipt                                 Ada, 3 hours ago
 ▶ drop    da8ad6f  Print everything                               Ada, 1 hour ago

 Enter start    r reword    s squash    f fixup    d drop    Ctrl-J down    Ctrl-K up    ? all keys
```

Nothing happens before you press `Enter`. `q` closes the page, and all is as it was.

| Key | What happens to the commit |
|:--|:--|
| `r` | *Reword:* it gets another message. iv opens the old one, and `:wq` goes on |
| `s` | *Squash:* it goes into the one above. You write one message for both |
| `f` | *Fixup:* the same, and its own message is gone |
| `d` | *Drop:* it is left out |
| `e` | *Edit:* Git stops after it, so that you can change its files |
| `p` | *Pick:* it stays as it is |
| `Ctrl-J` and `Ctrl-K` | It moves down, or up |
| `Tab` | Shows which files it changes |
| `u` | Takes back what you have changed on this page |

Select several with `V`, and a key is for all of them.

Commits that you made with [`c f`](commit.md), to repair an older one, stand below that one already. You only press `Enter`.

What you haven't committed waits until the end, and is then back in your files.

## Only one commit

On the [status page](git-status.md) and in the [history](history.md#see-all-commits-with-their-branches), put the cursor on a commit and press `r`. A menu shows what you can do:

| Keys | What it does |
|:--|:--|
| `r r` | Gives it another message |
| `r d` | Leaves it out |
| `r e` | Stops at it. Change the files, stage them, type `:gitcommit amend`, and then press `C` |
| `r i` | Shows it and all later ones as a list |

## On top of another branch

`Space g r o` asks for a branch, and puts your commits on top of it. `:gitrebase onto main` does the same without asking. So your branch has everything that `main` has, without a merge.

Get the newest `main` first, if others work on it.

## When Git stops

If two changes don't fit together, Git stops in the middle, and iv opens the first conflict. [Solve it](conflicts.md), stage it with `Space g s`, and go on with `Space g C`. The status page shows where you are:

```text
 Rebase of feat/refunds onto main  step 3 of 5   1 file with conflicts left
   now    pick    acf2ba7  Limit hours
   next   pick    673db20  Send a receipt
```

| On a page | In a text | What it does |
|:--|:--|:--|
| `C` | `Space g C` | Goes on |
| `r s` | `Space g r s` | Goes on without the commit where Git has stopped |
| `r i` | `Space g r i` | Shows the steps that are left. You can still change them |
| `A` | `Space g A` | Stops it all, and everything is as it was before |

## Go back

**`U` on a page, or `Space g U`, undoes the whole rebase in one step,** also after it is done. iv saves your branch and your files before it starts.

If the commits are pushed already, the page says so at the top. Others may have them, and your next push has to replace them.

## Take over a commit, or take one back

- **`c p` on a commit of another branch** takes it over into yours. Git calls this a *cherry-pick*. By name: `:gitpick a1b2c3d`.
- **`c v` on a commit** makes a new one that does the opposite. This is right for commits that others have already, because nothing disappears. By name: `:gitrevert a1b2c3d`.

`:gitundo` takes back both.

## Not in iv yet

- A rebase leaves merges out, and all commits then stand in one line. The page says so if there are some. `:terminal git rebase -i --rebase-merges main` keeps them.
- iv has no key to split a commit. Stop at it with `e`, and type `:!git reset HEAD~`. Then [stage and commit](commit.md) the parts, and press `C`.

See also: [Solving conflicts](conflicts.md), [Comparing branches, and history](history.md), [Committing](commit.md), [What has changed: the status of Git](git-status.md)
