<!-- search: git commit, commit message, amend, reword, COMMIT_EDITMSG, fugitive, :Git commit, lazygit, neogit, hook, pre-commit, husky, signing, gpg, save to git, check in, unstage -->
# Committing

Write a commit without leaving iv. First stage what belongs in it, [in a text](git.md#work-with-changes) or on the [status page](git-status.md). Then press `Space g c c`, or only `c c` on that page.

| Keys | Command | What it does |
|:--|:--|:--|
| `Space g c c` | `:gitcommit` | Commits what is staged |
| `Space g c a` | `:gitcommit amend` | Changes the last commit: its message, and with what is staged now |
| `Space g c r` | `:gitcommit reword` | Changes only its message. What is staged stays there |
| `c f` on the status page, on a commit | `:gitcommit fixup COMMIT` | Commits what is staged as a repair of that commit. [`Space g r i`](rebase.md) puts it in there later |
| `c p` on a commit of another branch | `:gitpick COMMIT` | [Takes it over](rebase.md#take-over-a-commit-or-take-one-back) into your branch |
| `c v` on a commit | `:gitrevert COMMIT` | Makes a new commit that does the opposite |

After `Space g c` and a short pause, a menu shows all of this. `-n` in it turns hooks off for this commit, as `--no-verify` does.

A window opens for the message. Below it, Git lists what will be committed, and shows every change.

To look at it once more before that, type `:gitreview staged`. There, [`u` takes a change out again](history.md#see-what-the-next-commit-has).

- **`:wq` commits.** So does `:w` and then `:q`.
- **`:q` leaves it.** Without saving the message, there is no commit.

If you quit all of iv after saving the message, it makes the commit first, and ends when Git is done.

The first line is the title. Leave the second one empty, and write as much as you like after that. Lines with a `#` at the start aren't part of the message.

## When there is no commit

- **Nothing is staged.** iv says so, and no window opens. `Space g d` shows [everything that you could stage](review.md).
- **A hook says no,** for example because a test fails. iv shows what the hook has said. Repair it, stage the repair, and press `Space g c c` again: your message is still there.
- **The message is empty.** Git wants at least one line.

If your key for signing asks for a password in the terminal, it can't do that here. `:terminal git commit` runs Git in a [window](terminal.md), where it can.

Change the last commit only if you haven't pushed it. Otherwise, others may already have the old one. [Rebase](rebase.md) changes older commits.

See also: [What has changed: the status of Git](git-status.md), [Git signs](git.md), [Reviewing changes before a commit](review.md), [Comparing branches, and history](history.md)
