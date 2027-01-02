<!-- search: gitcompare, :gitcompare, gitlog, :gitlog, gitshow, :gitshow, git log, git show, git diff main, compare branches, diff branches, pull request, PR, merge request, diffview, DiffviewOpen, DiffviewFileHistory, GV, flog, tig, lazygit, Gclog, 0Gclog, git log -L, line history, file history, history of a file, timeline, older version, old commit, stash, tag, merge base, who changed this, graph, git log --graph, git log --all, --oneline, commit graph, branch lines, network, gitk, git-graph -->
# Comparing branches, and history

See everything that your branch has changed, as in a pull request, or find out how a file became what it is.

```text
:gitreview main
```

| Keys | Command | What it does |
|:--|:--|:--|
| | `:gitreview main` | Shows what has changed since your branch has left `main`, committed or not |
| `Space g D` | `:gitcompare` | Lists branches, stashes, tags and commits, and compares your files with the one that you choose |
| `Space g l` | `:gitlog` | Lists the commits that have changed this file |
| `V`, then `Space g l` | `:10,20gitlog` | Lists only those that have changed the selected lines |
| `l` on the status page | `:gitlog!` | Shows [all commits](#see-all-commits-with-their-branches) of your branch and the main one. `:gitlog all` shows those of every branch |
| | `:gitshow` | Shows the last commit. `:gitshow a1b2c3d` shows another one |

Each comparison is [one text from all files](review.md), with the old lines in red. `]c` and `[c` go from change to change, and `Enter` goes to the file.

## Compare with a branch or commit

Press `Space g D` and type a part of a name, of a message, or the first characters of a commit.

- **`Enter` compares your files with it.** These are the files themselves: change them, and save with `:w`. `do` brings the old lines back.
- **`Tab` marks one, and `Enter` on a second one compares the two.** This can only be read, because neither of them is what is in your files. The one with the mark is the old side.
- **A stash shows what is in it.**

iv compares with the commit where both branches parted, as GitHub does. So you see what you have done, and not what others have added to `main` since then.

With names, you don't need the list: `:gitcompare v1.0` compares your files with a tag, and `:gitcompare main feature` two branches.

## Find out how something became what it is

`Space g l` shows what each commit has done to this file, next to the list. It also knows the older names of the file. If you have selected some lines, you see only those, also if you have changed the file since the last
commit.

- **`Enter` opens the whole commit,** with its message at the top, at the file that you came from. `Ctrl-O` comes back.
- **`Ctrl-D` compares your files with that commit** instead. So you can bring back old lines with `do`.

`Space g B` is faster if you only want to know [who wrote this line](git.md#work-with-changes).

## See all commits, with their branches

`:gitlog!`, or `l` on the [status page](git-status.md), shows the history with a line for each branch:

```text
 ee3a84b  ●─╮  main  Merge branch 'harbour'                       Ada, 2 hours ago
 5f041c3  │ ●  Draw the harbour                                   Ada, 5 hours ago
 9738ba6  ● │  Work of others                                     Bob, 1 day ago
 cd62f05  │ │ ●  feat/hours  Limit hours                         Ada, 2 days ago
 0fa5e06  ●─┴─╯  Count the berths                                 Ada, 3 days ago
```

| Key | What it does |
|:--|:--|
| `Enter` | Shows the commit. `q` goes back to the list |
| `l` | Shows all branches, or only yours and the main one again |
| `r` | [Changes the commit](rebase.md#only-one-commit): another message, another place, or leave it out |
| `c` | [Commits](commit.md). `c p` takes the commit over into your branch, and `c v` makes one that does the opposite |
| `D` | Compares your files with it |
| `y` | Copies its name |
| `q` | Closes the page |

`/` finds a word in a title, and `n` goes on, as in every text. The list has the last 20,000 commits.

## See what the next commit has

`:gitreview staged` shows what is staged. `u` takes the change at the cursor out of the next commit, or the lines that you have selected with `V`. Your files stay as they are.

## When something is missing

- Only the folder that iv works in is compared, if that is a part of the repository.
- Files that aren't text, links, and files over 1000 have only their name there, or aren't there at all.
- The history of a file is that of its last commit. New lines aren't in any commit yet, and iv says so.
- In a commit that merges two branches, you see what has come to the first one.

See also: [Reviewing changes before a commit](review.md), [Git signs](git.md), [Committing](commit.md), [Finding files and text](picker.md)
