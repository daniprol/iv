<!-- search: git push, git pull, git fetch, push, pull, fetch, upstream, set-upstream, origin, remote, force push, force-with-lease, rejected, non-fast-forward, fetch first, divergent, rebase, merge, autostash, tags, password, credential, token, ssh, passphrase, permission denied, prune, sync, lazygit, fugitive, no-verify, pull request -->
# Pushing and pulling

Press `p` twice on [the page of Git](git-status.md) to push your commits, and `F p` to pull. In a text, it's `Space g p p` and `Space g F p`.

Git talks to the server in the background. Go on working meanwhile, also with staging and committing. The top of the page says `Pushing ...` until it is done, and `p x` stops it.

## Pushing

`p` opens a menu. It says where your branch goes:

| Key | What it does |
|:--|:--|
| `p` | Pushes this branch. If it is new, it gets a place on the server, with the same name |
| `f` | Replaces the branch on the server with yours, after a question |
| `o` | Pushes to another server, if you have several |
| `t` | Pushes all tags |
| `-n` | A switch: the next key pushes without running your hooks |

After the first push of a branch, GitHub and GitLab answer with an address where you can open a pull request. iv shows it.

**If the server has commits that you don't have,** it refuses the push. Nothing is lost, and iv offers what to do:

```text
 What now?
 origin/main has commits that you don't have, so nothing was pushed.

 r   pull, put your commits on top of them, and push
 m   pull, merge them with yours, and push
 l   only look what is there
 f   replace them with your branch ...
```

If you don't know which one, take `r`. In a text, this menu waits behind `Space g p`, so that it never takes a key that you wanted to type.

### Replacing what is there

After a rebase or an amended commit, the server has an older version of your branch, and only a forced push replaces it. `p f` first shows which commits would be gone there, and who wrote them. Nothing happens until you press `y`.

If somebody pushes after you have read the list, Git refuses. So you never replace a commit that you haven't seen. Nobody can undo a forced push, and that's why iv asks each time.

## Pulling

`F` opens the menu for the other direction:

| Key | What it does |
|:--|:--|
| `p` | Gets the new commits of this branch, as your settings of Git say |
| `r` | The same, and puts your commits on top of them: `git pull --rebase` |
| `m` | The same, and merges both sides |
| `f` | Only looks what is new, and changes no file |
| `x` | The same, and forgets branches that are gone on the server |

- **If both sides have new commits** and your settings don't say how to join them, iv asks.
- **If changes that you haven't committed are in the way,** iv offers to put them away and to bring them back after it.
- **If there are [conflicts](conflicts.md),** the first one opens.

`U` on the page, or `Space g U`, takes a pull back: your branch and your files are as they were before.

## If Git wants a password

Git can't ask you for a password in the background. Most computers have a program that remembers it, and then nobody asks. If yours doesn't, iv says so and offers `t`, which runs the same command in [a terminal](terminal.md) below your text. There, type the password.

To be asked only once, let Git remember it:

- **On a Mac:** `git config --global credential.helper osxkeychain`
- **On Windows:** Git for Windows does it from the start.
- **On Linux:** `git config --global credential.helper cache` remembers it for 15 minutes. With GitHub, `gh auth setup-git` is easier.
- **With ssh:** run `ssh-add` once after you have started your computer.

## Commands

| Command | What it does |
|:--|:--|
| `:gitpush` | Pushes this branch. `:gitpush to fork` uses another server, and `:gitpush tags` pushes the tags |
| `:gitpush force` | Shows what would be replaced, and asks |
| `:gitpush stop` | Stops a push, a pull or a fetch |
| `:gitpull` | Pulls. `rebase`, `merge` and `autostash` can come after it |
| `:gitfetch` | Looks what is new on all servers. `prune` forgets branches that are gone |

`terminal` after any of them runs it where Git can ask you something.

See also: [What has changed: the status of Git](git-status.md), [Branches and stashes](branches.md), [Solving conflicts](conflicts.md), [Programs in a window](terminal.md)
