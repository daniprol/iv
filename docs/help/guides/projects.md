<!-- search: recent, recent files, recent projects, oldfiles, mru, browse oldfiles, startify, alpha, dashboard, launcher, workspace, open folder, find folder, switch project, change directory, start screen, cd, pwd, working directory, shada -->
# Projects and recent files

iv remembers which projects and files you had open, so that you can go back to them from anywhere.

Press `Space` and `p`, type a few letters of a folder, and press `Enter`.

| You type | To get |
|:--|:--|
| `Space p`, or `:projects` | Any folder of your home folder. Projects that you had open come first, and then others with Git |
| `:projects ~/garden` | The folder `garden`. `Tab` completes its name |
| `:pick recent` | The projects and files that you had open |

In the window, `Cmd-O` does the same as `Space p`, and `Ctrl-Shift-O` on Linux and Windows.

## Finding a folder

[The list](picker.md) has the same keys as the one for files, and shows what is in the folder. What is inside a project isn't in the list, and neither are hidden folders, `node_modules` and the like.

| Keys | Do |
|:--|:--|
| `Enter` | Works in this folder from now on, and shows its files |
| `Tab` | Looks inside the folder |
| `Ctrl-E` | Also finds what is hidden, and what is inside projects. Again: without those |
| `Ctrl-V`, `Ctrl-S` | Opens it [in a window of its own](window.md) on your desktop, and leaves everything here as it is |
| `~/` or `/`, and more of a path | Goes on from there: `~/code/` or `/srv/` |

`code/gar` finds `garden` in `code`.

## When iv starts without a file

The first screen shows what you can do, the folder where you started iv, and the projects and files that you had open before.

`j` and `k` or the arrows go through it, and `Enter` or a click opens a row. At the start, that is this folder. Without one, as in the window, it is the project that you had open last. So `Enter` alone goes on where you were.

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

A recent file opens without all this. Only when nothing else is open, iv goes to the project of the file too.

To go to a folder without all that, type `:cd ~/garden`. `:cd -` goes back to the one before, and `:pwd` says where you are.

## What counts as a project

A folder with `.git`, `.jj`, `.hg` or `.iv.lua` in it, as soon as you open a file in there. And each folder that you have opened with `:projects`. Your home folder is never one.

## Where iv remembers them

In `~/.local/state/iv/recent`, or in `$XDG_STATE_HOME/iv/recent`: the last 50 projects and 200 files. Only you can read it. To forget everything, delete that file. What doesn't
exist any more isn't in the list, and neither are the files that Git opens for messages.

See also: [Finding files and text](picker.md), [Settings](settings.md)
