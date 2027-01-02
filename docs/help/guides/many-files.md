<!-- search: multibuffer, multi buffer, excerpts, :cedit, edit quickfix, editable quickfix, quicker.nvim, edit search results, change many files, refactor, replace in all files, project wide replace, save several files -->
# Editing many files at once

Put all the places that a search found into one text, each with the lines around it, and edit them there. `:w` saves all the files.

Type `:grep total`, and press `i` in the list that opens:

```text
─ src/cart.ts ──────────────────────────
  let total = 0
  for (const item of items) total += item.price
⋯
  print(total)
─ src/mail.ts ──────────────────────────
  const text = `You owe ${total}`
```

Now it's a text like any other. Every key works: `cgn` and `.`, several cursors, macros, `:%s/total/sum/g`.

| Type | What it does |
|:--|:--|
| `i` in the list of places | Edits all of them as one text |
| `:cedit` | The same from anywhere |
| `:cedit 5` | The same, with 5 lines above and below each place. Without a number there are 2, and `:cedit 0` shows only the places |
| `Enter` | Goes to the file, to the same line. `Ctrl-O` comes back |
| `]q` and `[q` | Goes to the next place, and to the one before |
| `u` | Takes back the last change, in all the files that it was in |
| `:w` | Saves all the files that you have changed |
| `:q` | Closes the text. iv asks first to save, and `:q!` forgets your changes |

What you type is in the files at once, so a window that shows one of them follows. On the disk they change with `:w`.

## Where the places come from

From [the list of places](places.md), whatever has filled it:

- `:grep name`, or `:make` for the errors of a compiler.
- All the places where a name is used: `grr` lists them, `Ctrl-Q` puts them into the list, and `i` edits them. This needs a [language server](language-servers.md).
- Anything in [the picker](picker.md), with `Ctrl-Q`.

A [rename in several files](language-servers.md#renaming-in-several-files) and [the changes that Git knows](review.md) open as such a text too, with the old lines between the new ones.

## Good to know

- Names of files and the `⋯` are no lines of the text. You can't delete them by mistake, and `:%s` doesn't change them.
- `⋯` means that lines are left out. `J` doesn't join lines across it, and iv says why.
- If another program changes a file, the text follows. If you have changed the same file, `:w` saves the other files and says which one is left. `Enter` goes there, and then [you decide](files.md).
- What you type waits until all files are there, which can take a moment on a slow disk. `Ctrl-C` goes on without the missing ones.
- It holds 1,000 files and 10,000 places. If there are more, iv says so, and the list keeps them.
- `K`, `gd` and `:rename` work here, and a rename then shows its own places. Completing names only works in the file itself.

See also: [Going through a list of places](places.md), [Replacing text](replace.md), [Typing in many places at once](many-cursors.md)
