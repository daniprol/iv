<!-- search: file tree, tree, explorer, file explorer, sidebar, side bar, nvim-tree, neo-tree, nerdtree, netrw, Ex, Explore, Lexplore, oil, drawer, ctrl-n, new file, create file, rename file, rename imports, update imports, move file, delete file, copy file, new folder, mkdir, mv, rm, touch, trash, git status, icons, nerd font -->
# Files in a tree

See the files of your project at the left, with what Git and the language servers say about them, and change them there.

`Ctrl-N` opens the tree and goes to it. In the tree, it closes it. `:tree` does the same, and `:tree ~/notes` shows another folder.

`iv .` in the shell and [opening a project](projects.md) show it too. If the screen has less than 60 columns, the tree takes all of it, and closes when you open a file.

The tree follows you: when you go to another file, its folders open and the cursor of the tree stands on it.

## Keys in the tree

| Key | What it does |
|:--|:--|
| `Enter`, `l` or a click | Opens the file, or unfolds the folder |
| `h` | Closes the folder, or goes to the one around it |
| `Tab` | Shows the file, and you stay in the tree |
| `Ctrl-V`, `Ctrl-S` | Opens the file in a window next to the others, or below |
| `a` | Makes a file. Type its name and `Enter`. With a `/` at the end, it is a folder, and `views/home.ts` makes both |
| `r` | Gives it another name. `../lib/money.ts` also moves it |
| `d` | Deletes it, after a question |
| `x` or `y`, then `p` | Cuts or copies it, and puts it into the folder at the cursor |
| `u` | Takes the last change of files back |
| `Y` | Copies the path as text |
| `W` | Closes all folders |
| `H` | Hides what Git ignores, and names that start with a dot. Again, and they are back |
| `-` | Shows the folder around this one |
| `q` | Closes the tree |
| `?` | Shows these keys |

The other keys do what they always do: `j`, `gg` and `Ctrl-D` move, and `/` searches in what you see. Select several lines with `V`, and `d`, `x` and `y` are about all of them. To find a file by its name in the whole project, `Ctrl-P` is faster: see [Finding files and text](picker.md).

## Signs

| Sign | Means |
|:--|:--|
| `●` blue | Changed since the last commit |
| `+` green | New, or not in Git yet |
| `→` blue | Renamed |
| `−` red | Deleted. It stands next to the folder where the file was |
| `!` red | [A conflict](conflicts.md) that you have to solve |
| `✗` red | The language server has found an error |
| `▲` yellow | It has found a warning |
| `*` | You haven't saved it yet |

A closed folder shows the signs of what is in it. What Git ignores is pale. The last line says the same in words, such as `src/main.ts  changed, 1 error`.

## Nothing gets lost

- No key replaces a file that is there already.
- Deleted files go to the trash of your system, and `u` brings them back. If there is no trash for this disk, the question says "for good". The option `trash` turns the trash off.
- Before iv deletes something or changes several files, it lists what will happen, and waits for `y`.
- Files that are open follow their new names, with everything that you haven't saved.

## Imports follow

Rename or move a file while a [language server](language-servers.md) runs, and the imports of it in other files change too. iv opens those files and saves none, so you can look first. `:wa` saves them all. `u` in the tree gives the file its old name back, and the imports with it.

Not every server can do this. Those for TypeScript and Rust can. iv waits at most three seconds for the answer, and then renames the file alone and says so.

## Make it yours

```lua
iv.opt.treewidth = 40
iv.opt.nerdfont = true
iv.keymap.set("n", "<Space>e", function() iv.cmd("tree") end, { desc = "Files" })
```

`nerdfont` shows an icon for the kind of each file. It needs a font with such icons, for example from [nerdfonts.com](https://www.nerdfonts.com). iv can't find out which font your terminal uses, so it is off until you say so.

To see the tree each time iv starts, put `iv.cmd("tree")` at the end of your settings.

See also: [Opening and saving files](files.md), [Git signs](git.md)
