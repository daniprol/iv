<!-- search: merge conflict, merge conflicts, resolve, resolving, mergetool, git mergetool, vimdiff, three-way, 3-way, diff3, ours, theirs, current, incoming, accept both, rebase, git rebase --continue, git merge, cherry-pick, revert, abort, HEAD, unmerged, both modified, gittake, gitcontinue, gitmergewindow -->
# Solving conflicts

When Git can't join two changes, it stops and writes both into the file. iv shows what you can choose, right above them.

```text
Conflict 1 of 2  Space g  1 main  2 feat/auth  3 both  0 none  m side by side
<<<<<<< HEAD
  const hours = 1
=======
  const hours = 8
>>>>>>> feat/auth
```

Each side has a colour, and its name in the row has the same one. The names are those of your branches. In a rebase, the first side is the branch that your commits go onto, and the second one is your own commit.

## From the first conflict to the last

| You type | iv |
|:--|:--|
| `]x` and `[x` | Goes to the next conflict, or the previous one. After the last one in a file, it opens the next file that has some |
| `Space g 1` | Takes the first side |
| `Space g 2` | Takes the second side |
| `Space g 3` | Takes both, the first side on top |
| `Space g 0` | Takes none of them |
| `Space g s` | Saves and stages the file, when no conflict is left in it |
| `Space g C` | Goes on with the merge or rebase, when all files are staged |

You can also click on a name in the row. `u` brings a conflict back.

Often neither side is right as it is. Then take the one that is closer, or both, and change the text as always. You can also delete the lines with `<<<<<<<`, `=======` and `>>>>>>>` yourself: iv only looks at the text.

After each step, the row says what comes next. If a rebase stops again at a later commit, iv opens the next conflict.

## Several at once

- `V` and some lines, then `Space g 1`, solves all conflicts in these lines.
- `:gittake! 2` takes the second side in the whole file. `:gittake! both` and `:gittake! none` work too.

## Side by side

`Space g m`, or `:gitmergewindow`, opens three windows: the file with only the first side at the left, your file in the middle, and the file with only the second side at the right. They scroll together. Only the one in the middle can be changed, with the same keys as above. `Space g m` closes the other two again.

## Files that one side has deleted

One branch has changed the file, and the other one has deleted it. Then there is nothing to choose inside the file, and the row at the top asks whether to keep it or to delete it. An image also has no lines. `Space g 1` or `Space g 2` takes the whole image of one side.

## Good to know

- To see what was there before both changes, run `git config --global merge.conflictStyle zdiff3` once. New conflicts then have a third part, in grey.
- To give up, press `Space g A`. Everything is then as it was before the merge or the rebase. `Space g U` brings you back into it.
- The [status page](git-status.md), `Space g g`, says what is under way and how many files are left.
- At the end of a merge, `Space g C` opens [the message of the commit](commit.md). `:wq` commits.
- In a [rebase](rebase.md), iv goes from conflict to conflict by itself, and opens a message where a step asks for one. `Space g r s` leaves out the commit that doesn't fit.
- Problems that a [language server](language-servers.md) finds inside a conflict aren't shown. They come back when it is solved.

See also: [Changing commits: rebase](rebase.md), [Reviewing changes before a commit](review.md), [Committing](commit.md), [Git signs](git.md)
