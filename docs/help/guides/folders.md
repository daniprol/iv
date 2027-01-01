<!-- search: netrw, oil, vinegar, dirvish, explore, Ex, Lexplore, file, tree, explorer, browser, sidebar, directory, rename, move, copy, delete, trash, bin, mkdir, rmdir, mv, cp, rm, touch, batch, bulk, many, new, create, folder, project, manager -->
# Changing folders like text

Open a folder, and its files are lines. Change the lines as you change any text, and save: iv renames, moves, copies, creates and deletes the files.

| You type | iv |
|:--|:--|
| `:folder` | Shows the folder of this file, with the cursor on it |
| `:e docs` | Shows this folder. So does `iv docs` in your shell |
| `Enter` | Opens the file or the folder of this line |
| `-` | Goes to the folder above |
| `:w` | Shows what would happen to your files, and asks |
| `:e!` | Reads the folder again, and forgets what you have changed in the text |

## What a change means

| You do | After `:w` |
|:--|:--|
| Change a name | The file has the new name |
| `dd` | The file goes to the trash |
| `yyp`, and another name | There is a copy, also of a whole folder |
| `o` and a name | There is a new, empty file |
| `o` and a name with `/` at the end | There is a new folder |
| `o` and `docs/new.md` | There is a new file in `docs`, and `docs` too if it wasn't there |
| `dd`, and `p` in another folder | The file has moved there |
| Write `old/` in front of a name | The file has moved into the folder `old` |

Everything that works in a text works here. To rename a hundred files, use a [column of cursors](many-cursors.md) or a [recorded macro](macros.md). The order of the lines doesn't matter, and an empty line means nothing.

## Nothing happens before you say yes

`:w` shows a list of all changes, with what you delete at the top. Press `y` to do it. With `n` or `Esc`, no file changes, and your text stays as it is.

iv does all of it or nothing. If something goes wrong halfway, such as a full disk, it takes back what it has done so far and tells you why. It never replaces a file that is there already. Two files can swap their names, though.

## Taking it back

Press `u` until the text is as it was, and save again. The files get their old names, and deleted ones come back from the trash.

The trash is the one of your system, so you find the files there too. With `iv.opt.trash = false`, iv deletes files for good. It also does that on a disk that isn't the one with your trash. Then the list says `for good`.

## Good to know

- You see hidden files too, in a pale colour.
- A file that you have open keeps its text and your changes when it gets a new name.
- When another program changes the folder, you see that, unless you are changing it yourself.
- iv doesn't move files to another disk.

## `-` in every file

In Vim, `-` goes up one line, and so it does in iv, except in a folder. If you would rather use it to open the folder of your file, write this in your [settings](settings.md):

```lua
iv.keymap.set("n", "-", function() iv.cmd("folder") end, { desc = "Folder of this file" })
```
