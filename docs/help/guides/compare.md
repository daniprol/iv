<!-- search: diffsplit, :diffsplit, :diffs, diffthis, :diffthis, diffoff, :diffoff, diffget, diffput, do, dp, vimdiff, nvim -d, vim diff mode, scrollbind, compare files, compare two files, compare windows, side by side, side-by-side, split diff, two columns, three files, kdiff3, meld, beyond compare, difftool, git difftool, diffopt -->
# Comparing two texts side by side

`:diffsplit old.txt` opens another file left of yours and shows what is different.

```text
 1  Water the roses          │ 1  Water the roses
-2  Plant three red tulips   │+2  Plant three white tulips
                             │+3  Buy a new hose
 3  Call Ada                 │ 4  Call Ada
-4  Pay the gardener         │
```

Lines that belong together are always next to each other. Where one text has no such line, it leaves the place empty. Both windows scroll together, and they also stay in step while you type, or when a long line takes several rows.

## Keys

| You type | iv |
|:--|:--|
| `]c` and `[c` | Goes to the next difference, or the previous one |
| `do` | Gets the lines of the other window for the difference at the cursor |
| `dp` | Puts your lines into the other window |
| `Ctrl-W w` | Goes to the other window, to the line next to this one |
| `zo` and `zR` | Opens one fold, or all of them. What is the same in both texts is folded, except for six lines around each difference |
| `:diffupdate` | Folds it again |
| `:diffoff` | Ends the comparison, and both windows stay. `:diffoff!` ends it for all windows |

**Only some lines:** select them with `V`, and then type `:diffget` or `:diffput`.

In a line that has only changed a little, the words that are different stand out.

## Windows that are open already

Type `:diffthis` in one window, and then in the other one. A third one can join in the same way. The window on the right is the one that the others are compared with.

## From the command line

```sh
iv -c 'diffsplit old.txt' new.txt
```

## With Git

`Space g t` compares your file with its staged version, and [Git signs](git.md) tells more about that. `Space g d` shows [the changes of all files](review.md), in a wide window side by side too.

See also: [Several windows](windows.md), [Folding code](folds.md), [Reviewing changes before a commit](review.md)
