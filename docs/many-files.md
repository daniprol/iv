# Text from several files in one buffer

A search finds 14 places in 9 files. You want to look at each with the lines around it, change most of them in slightly different ways, and save.
This page says how iv does that, and why. The code is in `iv/excerpts/`, and the guide for users is [Editing many files at once](help/guides/many-files.md).

## What people see

`:grep total` fills [the list of places](help/guides/places.md), as in Vim. `i` in that list, or `:cedit` anywhere, opens the same places as one text:

```text
─ src/cart.ts ─────────────────────────────────────────
  11  const items = load()
  12  let total = 0
  13  for (const item of items) total += item.price
  ⋯
  40  function show() {
  41    print(total)
  42  }
─ src/mail.ts ─────────────────────────────────────────
   7    const text = `You owe ${total}`
```

- Every key works, since it is a text like any other: `ciw`, `.`, macros, many cursors, `:%s`.
- What you change is changed in the file at once, and every window that shows the file follows. Nothing is on the disk until `:w`, which saves all the files.
- `u` takes back the last change, in all files that it was in.
- `Enter` goes to the file, and `Ctrl-O` comes back. `]q` and `[q` go from place to place.
- The line numbers are those of the files. Lines with the name of a file, and the `⋯` where lines are left out, aren't part of the text. So `dd` can't
  delete them, `yG` doesn't copy them, and `:%s` doesn't change them.

It is a way to look at the list, and not a second list. Whatever fills the list can be edited like this: `:grep`, `:make`, and `Ctrl-Q` in the picker, so also the
references of a name. `:gitreview` and a rename in several files show changes in the same way, and [that page](agent-edits.md) says what is different there.

## What others do

- **Zed** calls it a multibuffer. Cursors, undo and saving go through it to the real buffers, and that is what we want too. Its text is a tree over pieces of
  other trees, and everything in Zed works with such a text. In iv, everything works with `edit.Text`.
- **quicker.nvim** lets you edit the quickfix list of Neovim. It writes your lines into the files when you save, if the lines there are still those
  that it knows. Until then no other window sees the change, lines can't be added or deleted, and a change of the file in between is a conflict.

## How it works

An **excerpt** is some neighbouring lines of an open file. The **joint text** is an ordinary `edit.Buffer` with the lines of all excerpts, one after the other.
So Vim's keys, drawing, scrolling and searching need to know nothing.

**The files are the truth.** They are open as ordinary buffers, without a window. The joint text is only a copy of parts of them, and can be made again
at any time. That is why nothing can get lost in it, and why saving, recovery after a crash, and language servers needed no change: they see buffers.

Changes go both ways, and always at once:

1. **From the joint text to the files** (`to_files.blood`). All that one key has done is one edit. iv cuts it where one excerpt ends and the next begins, and changes the
   files.
2. **From a file to the joint text** (`from_files.blood`). Somebody types in a window of the file, undoes something there, or another program has written it. The excerpts
   move along, as marks do, and their lines are copied again.

The RFC wanted windows that show a buffer through a list of excerpts. Then every motion, operator and search would have to know that a position can be in another file. That is a change
of all of `vim` and `view` for one feature. The copy costs a few hundred lines in one folder, and a comparison of the visible text with the file in tests.

### What can't be done

Each excerpt is whole lines. A key that would join a line with one that doesn't come after it in the file, such as `J` at the end of an excerpt, does nothing and says why. The same
for replacing lines of several excerpts by another number of lines: nobody could say which line belongs to which file. Deleting, indenting and replacing in lines works across files.

### Two places close to each other

Excerpts of the same file never overlap. If their lines would touch, or a single line would be left out between them, they become one. So each line of a file is at most
once in the joint text, and no change has to be made twice.

### While files load

The text grows from the top to the bottom as the files come. Until the last one is there, keys wait, as they do for any file that is loading. Otherwise `:%s` would leave out
the files that come later, and nobody would notice. `Ctrl-C` goes on with the files that are there, and iv says how many are missing.

### Undo

Each file has its own undo, and keeps it. The joint text has none. Instead, iv notes for each change which files went from which step to which one. `u` in the joint text goes back
in all of them, and `Ctrl-R` forward. Two cases:

- **You changed the file in its own window after that.** That counts as a change like any other, and `u` takes it back first. It's the same as with two windows of one file.
  A new version from the disk counts too.
- **You have taken it back there already,** or a part of it. Then `u` only does the rest.

After undo, the joint text shows the same lines of the file as before the change, and not only those that were left.

### When a file changes elsewhere

As for every open file: if you haven't changed it, iv loads it again, and the joint text follows. If you have, nothing happens until you save. Then the worker sees that the
file isn't the one that we have read, and refuses. iv saves the other files and says which one is left. `Enter` goes there, and `:e!` or `:w!` decides.

### Saving

`:w` saves every file that has changed, each in the way iv always saves. There is no way to replace several files at the same moment, so a power cut in between can leave some
new and some old, each of them complete. `:q` refuses while there is something to save. `:q!` throws away only what isn't saved since the joint text was opened.

### A rename before it happens

In one file, `:rename` changes the name at once, and you see it. In nine files you don't see it, and `:wa` would save changes that nobody has looked at. So a server's changes
in other files than the one at the cursor open as a joint text, with the old lines of [a review](agent-edits.md). That is `server_changes.blood`:

- **iv makes the changes first, and then shows them.** They are in the texts, and nothing is on the disk. So all that we have works: undo, editing, saving, and the next question to
  the server, which already knows the new name. A list of proposals would need all of that again.
- **All files or none.** iv waits until the last file is there. If one of them isn't what the server knows, or somebody presses `Ctrl-C`, nothing has changed.
- **Yes and no are keys that people know:** `:wq` and `:q!`. The second also takes back what a window shows, because a name that is new in some files only would be wrong. What wasn't saved
  before the rename stays.
- **`do` leaves out one place.** In Neovim, it gets the old lines of a difference. It also works in `:gitreview`.
- The cursor is where it was, and its file comes first.
- If somebody is already typing or has gone to another file when the answer comes, or if there are more than 1,000 files, iv changes the texts out of sight and says how many, as it did before.

In each changed line, the new words have another colour (`new_words.blood`). A rename often changes one word of a long line.

## Limits

- At most 1,000 files and 10,000 places. The list keeps the others, and iv says how many are missing.
- Opening hundreds of files must not start hundreds of `git` processes, or tell a language server about each. So plugins and servers only hear of a file when it
  is opened or changed, or when somebody asks a server about it. Until then, its buffer is `unseen`.
- Colours, problems and Git signs are those of the files. So are `K`, `gd`, `:rename` and the indentation. Completions, folds and text objects such as `if` aren't there yet.
- A screen reader doesn't say when the cursor comes into another file.
- A key costs more than in an ordinary text, because the places of all excerpts are counted again. With 10,000 places in 1,000 files it takes about 2 ms, and with 1,000
  places in 100 files 1 ms.

## Later

- More lines above and below one excerpt, and not only for all of them with `:cedit 5`.
