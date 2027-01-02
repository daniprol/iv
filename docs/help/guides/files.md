<!-- search: tabs, tab bar, tabline, showtabline, buffer line, bufferline.nvim, barbar, w, wq, e, edit, write, save, autoread, fileencoding, fileformat, bomb, dos, crlf, utf-16, latin1, readonly, reload, recover, crash, swap, swapfile, autosave, open, quit, recovery, line, endings, windows, unix, encoding, backup, ^M, gf, gF, go to file, alternate file, Ctrl-^, Ctrl-6, previous file, fixendofline, eol, final newline, buffer, buffers, ls, bd, bdelete, bn, bp, bnext, close file, close buffer, next file, ]b, [b, wqa, xa, cq, saveas, enew, update, bufdo, git commit, undofile, undodir, persistent undo, undo after quitting -->
# Opening and saving files

iv saves a file the way it found it, and never replaces something that you haven't seen.

| You type | iv |
|:--|:--|
| `:w` | Saves the file |
| `:w notes.txt` | Saves the text under this name, if there is no such file yet |
| `:w!` | Saves, whatever speaks against it |
| `:w ++p src/new/main.py` | Makes the folders too, if they don't exist yet |
| `:up` | Saves, but only if something has changed |
| `:wa` | Saves all files that have changed |
| `:saveas notes.txt` | Saves the text under this name, and goes on with that file |
| `:e notes.txt` | Opens a file |
| `:e +12 notes.txt` | Opens it at line 12. `:sp` and `:vs` can do that too |
| `:e` | Loads the file of this window again, if you have changed nothing |
| `:e!` | Loads it again, and throws away what you haven't saved. Undo brings it back |
| `:enew` | Shows a new empty text |
| `:wq` | Saves and quits |
| `:wqa` or `:xa` | Saves all files that have changed, and quits |
| `:cq` | Quits without saving, and says that something went wrong. Git then makes no commit |
| `:recover` | Brings back what you hadn't saved when iv crashed |
| `:recover!` | Deletes it instead |

iv can [change the text before it saves it](settings.md#formatting-a-file-when-you-save-it), for example to format it.

## Going to another file

| Keys | iv |
|:--|:--|
| `gf` | Opens the file whose name is at the cursor, or the one that you have selected |
| `gF` | The same, and goes to the line after the name, as in `main.c:12` or `File "main.py", line 12` |
| `Ctrl-W f`, `Ctrl-W F` | The same in a second window |
| `Ctrl-^` or `:e #` | Goes back to the file that this window showed before. Again, and you are here again |

iv looks for the file next to the one that you are in, and then in the folder that iv works in. On many keyboards, `Ctrl-6` is easier to find than `Ctrl-^`, and does the same.

An open file comes back with the cursor where it was. `Ctrl-O` goes back too, [place by place](going-back.md).

## The files that are open

A file stays open when you go to another one, with its undo and everything that you haven't saved.

| You type | iv |
|:--|:--|
| `]b` and `[b`, or `:bn` and `:bp` | Shows the next open file, or the one before |
| `:b main` | Shows the open file with `main` in its name |
| `:ls` or `:buffers` | Lists them, to choose one |
| `:bufdo %s/old/new/e` | Runs a command in each of them. `:wa` saves them after that |
| `:bd` | Closes this file. Its window stays, and shows the file before |
| `:bd!` | Closes it, and throws away what you haven't saved |

To see their names all the time, in a row above the text:

```lua
iv.opt.bufferline = "multiple"
```

With `"multiple"`, the row is there as soon as two files are open, and with `"always"` from the start. A `*` stands before a file that you haven't saved. Click on a name to show the file, and click with the middle button to close it. If two files have the same name, you see their folders too. If there is no room for all, a `…` stands for the others.

## When another program changes the file

iv looks every second. If you have changed nothing, you see the new version at once, and undo goes back to the old one. If you have, iv tells you and does nothing. Then `:e!` loads the other version, and `:w!` keeps yours. `:w` alone never replaces a change that you haven't loaded.

## Undo after you close iv

Save a file, quit, and open it again tomorrow: `u` takes back what you did today, and `Ctrl-R` does it again. You don't have to set anything up for that.

It only works if the file is exactly as iv saved it. If another program has changed it, undo starts anew, because the old steps would damage the new text. If Git brings the old text back, they are there again.

iv keeps the steps in `~/.local/state/iv/undo`, or in `$XDG_STATE_HOME/iv/undo`. Only you can read them. But they have text in them that you have deleted from a file, so keep these limits in mind:

- For each file, iv keeps the last 1,000 steps, and no more than about 4 MB.
- It deletes them when you haven't saved the file for 90 days. To forget everything now, delete the folder.
- It keeps nothing for files in folders such as `/tmp`, and nothing for those in `.git`. Password managers and `sudo -e` let you edit secrets there.

If you don't want this at all, switch it off in your [settings](settings.md):

```lua
iv.opt.undofile = false
```

## Encodings and line ends

The text in iv always has simple line ends. The file keeps what it had:

- UTF-8, and UTF-16 with a byte order mark.
- Latin-1, if the file can't be UTF-8. If you type a character that Latin-1 doesn't have, such as €, `:w` says so, and `:w!` saves the file in UTF-8.
- Windows line ends, if all lines have them. If only some do, you see `\r` at the end of those.

## The end of the last line

When you save, iv ends the last line with a newline, as Vim does. Git and many other programs expect that. If a file had none, saving adds it, also if you have changed nothing else.

To leave such files as they are, switch the option `fixendofline` off in your [settings](settings.md):

```lua
iv.opt.fixendofline = false
```

A new file gets its newline all the same. An empty one stays empty.

## Files that aren't text

iv shows [images](images.md). In all other files, bytes that are no characters show as �. Saving would lose them, so `:w` refuses, and `:w!` does it anyway.

## Large files

iv shows the first lines at once and loads the rest. What you type in the meantime waits until the file is complete. Files over 1 GB don't open yet.

## If the power goes while you save

Then you have the old file or the new one, and never half of one. iv writes a new file next to the old one, waits until it is on the disk, and then gives it the old name. Permissions stay, and a link still leads to the file.

Some files have to be overwritten where they are: those with several names (hard links), and those in a folder where you may not make files. A crash in that moment could leave half of the file. So iv keeps a copy of your text first, and offers it after the crash.

## If iv or the computer crashes

Open the file again. iv says that there is a lost text, and `:recover` brings it back. All but the last two seconds is there. The file itself hasn't changed, and undo goes back to it. Save with `:w` if you want to keep the lost text. A text that never had a name comes back when you start `iv` without a file.

The same happens when you close the window of the terminal, or when your connection to another computer breaks. Then nothing is missing.

For this, iv keeps what you type in `~/.local/state/iv/recovery`, or in `$XDG_STATE_HOME/iv/recovery`. Only you can read it. iv deletes it when you save the file or quit.
