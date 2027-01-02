<!-- search: git commit, commit message, amend, reword, COMMIT_EDITMSG, fugitive, :Git commit, lazygit, neogit, hook, pre-commit, husky, signing, gpg, save to git, check in, unstage -->
# Committing

Write a commit without leaving iv. First [stage](git.md#work-with-changes) what belongs in it, then press `Space g c c`.

| Keys | Command | What it does |
|:--|:--|:--|
| `Space g c c` | `:gitcommit` | Commits what is staged |
| `Space g c a` | `:gitcommit amend` | Changes the last commit: its message, and with what is staged now |

A window opens for the message. Below it, Git lists what will be committed, and shows every change.

To look at it once more before that, type `:gitreview staged`. There, [`u` takes a change out again](compare.md#see-what-the-next-commit-has).

- **`:wq` commits.** So does `:w` and then `:q`.
- **`:q` leaves it.** Without saving the message, there is no commit.

If you quit all of iv after saving the message, it makes the commit first, and ends when Git is done.

The first line is the title. Leave the second one empty, and write as much as you like after that. Lines with a `#` at the start aren't part of the message.

## When there is no commit

- **Nothing is staged.** iv says so, and no window opens. `Space g d` shows [everything that you could stage](review.md).
- **A hook says no,** for example because a test fails. iv shows what the hook has said. Repair it, stage the repair, and press `Space g c c` again: your message is still there.
- **The message is empty.** Git wants at least one line.

If your key for signing asks for a password in the terminal, it can't do that here. `:terminal git commit` runs Git in a [window](terminal.md), where it can.

Change the last commit only if you haven't pushed it. Otherwise, others may already have the old one.

See also: [Git signs](git.md), [Reviewing changes before a commit](review.md), [Comparing branches, and history](compare.md)
