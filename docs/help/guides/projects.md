<!-- search: recent, recent files, recent projects, oldfiles, mru, browse oldfiles, startify, alpha, dashboard, launcher, workspace, open folder, switch project, cd, pwd, working directory, shada -->
# Projects and recent files

iv remembers which projects and files you had open, so that you can go back to them from anywhere.

Start `iv` without a file, press `Enter`, type a few letters of what you want, and press `Enter` again.

| You type | To find |
|:--|:--|
| `Enter` on the start screen, or `:pick recent` | A project or a file that you had open |
| `:projects` | Only projects |
| `:projects ~/garden` | The folder `garden`, which from then on is a project in the list |

[The list](picker.md) has the same keys as the one for files. For a project, it shows the files that you had open there, or its `README.md` if there are none yet.
A click on a project or a file of the start screen opens it too.

`Ctrl-S` or `Ctrl-V` on a project opens it [in a window of its own](window.md) on your desktop, and leaves everything here as it is.

To have a key for it, put this in your `init.lua`:

```lua
iv.keymap.set("n", "<Space>p", function() iv.cmd("projects") end, { desc = "Go to another project" })
```

## What opening a project does

iv works in its folder from then on, as if you had started it there, and shows its files [as a tree](file-tree.md). Next to it are the files that you had open there.

- `Ctrl-P`, `:pick text` and names such as `:e notes.txt` are about this folder.
- Programs that your scripts run start there.
- Its `.iv.lua` runs, [if you trust it](settings.md). What the project before had set is gone.

If you would rather see a list of all files to search in, put this in your `init.lua`:

```lua
iv.opt.openfolder = "files"
```

Files that are open stay open. The folder of your shell doesn't change either.

A recent file opens without all this. Only from the start screen, when nothing else is open, iv goes to the project of the file too.

To go to a folder without all that, type `:cd ~/garden`. `:cd -` goes back to the one before, and `:pwd` says where you are.

## What counts as a project

A folder with `.git`, `.jj`, `.hg` or `.iv.lua` in it, as soon as you open a file in there. And each folder that you have opened with `:projects`. Your home folder is never one.

## Where iv remembers them

In `~/.local/state/iv/recent`, or in `$XDG_STATE_HOME/iv/recent`: the last 50 projects and 200 files. Only you can read it. To forget everything, delete that file. What doesn't
exist any more isn't in the list, and neither are the files that Git opens for messages.

See also: [Finding files and text](picker.md), [Settings](settings.md)
