<!-- search: send to quickfix, ctrl-q, pick, picker, fuzzy, find file, open file, telescope, fzf, grep, live grep, ripgrep, search in files, project search, regex, regular expression, glob, include, exclude, file type, resume, buffers, ls, command palette, ctrl-p, ctrl-g, ctrl-e, gitignore, hidden files, ignored, node_modules, everywhere, whole computer, home folder, any file, absolute path -->
# Finding files and text

Type a few letters of a file, a text or a command, and choose from what iv finds.

Press `Ctrl-P`, type some letters of the file, and press `Enter`.

| You type | To find |
|:--|:--|
| `Ctrl-P` or `:pick files` | A file in the folder where you started iv, or in the [project](projects.md) that you have opened |
| `:pick text` | A line in one of these files |
| `:pick word` | The selected text in all of these files, or the word at the cursor |
| `:pick buffers` | A file that you had open since iv started. `Enter` alone goes back to the last one |
| `:pick recent` | [A project or a file](projects.md) that you had open before, also last week |
| `Space p` or `:projects` | [A folder](projects.md#finding-a-folder) to work in |
| `:pick last` | What you looked for before: the same list again, with what you had typed, at the same place |
| `:pick commands` | A command or a key, by what it does |

Files that you had open lately come first, also those from last week. So `Ctrl-P` and then `Enter` goes back to the file before this one.

`:pick files docs` and `:pick text docs` look only in the folder `docs`.

## Any file of your computer

The list starts with the folder that iv works in. While it is open, you can look further:

| Keys | Do |
|:--|:--|
| `Ctrl-G` | Looks everywhere in your home folder. Again: only in this folder |
| `Ctrl-E` | Also finds what is hidden and what Git ignores. Again: without those |
| `~/` or `/`, and more of a path | Goes on from there: `~/code/` or `/etc/hosts`. `Tab` or `Enter` goes into a folder |

What you have typed stays, so you can type a name first, and press `Ctrl-G` when the file isn't here. `Ctrl-G` and `Ctrl-E` are for `:pick text` too.

If iv works in your home folder itself, as it does when you start it from the Dock, the list starts with everywhere.

To have a key for each of them, put this in your `init.lua`:

```lua
iv.keymap.set("n", "<Space>/", iv.picker.text, { desc = "Find text in files" })
iv.keymap.set({ "n", "v" }, "<Space>w", iv.picker.word, { desc = "Find this word in files" })
iv.keymap.set("n", "<Space>b", iv.picker.buffers, { desc = "Go back to a file" })
iv.keymap.set("n", "<Space>.", iv.picker.last, { desc = "Go back to the last list" })
iv.keymap.set("n", "<Space>:", iv.picker.commands, { desc = "Find a command" })
```

## While the list is open

| Keys | Do |
|:--|:--|
| `Enter` | Opens the selected line of the list |
| `Ctrl-S`, `Ctrl-V` | Opens it in a new window, above this one or next to it |
| `Down`, `Up`, or `Ctrl-N`, `Ctrl-P` | Selects the next one, the one before |
| `Tab`, `Shift-Tab` | Marks the line, or takes its mark away, and goes down or up. Then `Enter` opens all marked files |
| `Ctrl-Q`, `Ctrl-L` | [Puts everything that matches into a list](#going-through-everything-that-matches) |
| `PageDown`, `PageUp` | Goes ten lines down or up |
| `Ctrl-F`, `Ctrl-B` | Scrolls the preview |
| `Ctrl-W`, `Ctrl-U` | Deletes a word, or all that you have typed |
| `Escape`, `Ctrl-C` | Closes the list |
| A click, two clicks | Selects, opens |
| The wheel | Goes through the list, or scrolls the preview |

You can type on without waiting. If you press `Enter` before iv has found something, it opens the file as soon as it has.

## Going through everything that matches

`Ctrl-Q` closes the picker and puts all that matches into the [list of places](places.md), which Vim calls the quickfix list. That is for work in many files: `]q` goes to the next place, and `:cdo s/old/new/` changes the line at each of them.

- If you have marked some with `Tab`, only those go there.
- All matches go there, also those after the 500 that the picker shows. iv tells you if there are more than 100,000.
- In the window on Linux, `Ctrl-Q` closes iv, so use `Ctrl-L` there.

## What to type

Type one word or several, in any order. All of them have to match.

- **For files, commands and buffers,** the letters of a word can have others between them: `edbl` finds `editor.blood`.
- **For text,** each word has to be in the line as you type it: `fn open` finds all lines with `fn` and `open`.
- **For a line of a file,** type or paste what programs write: `main.py:42`, or `src/main.py:42:7` for a column too.
- **Capital letters** only matter if you type one.

| You type | It matches |
|:--|:--|
| `^src` | What starts with `src` |
| `.md$` | What ends with `.md` |
| `!test` | What doesn't have `test` in it |
| `'main` | The word `main` itself, without other letters between |
| `two\ words` | The words with exactly one space between them |

## Patterns, and only some files

These are for `:pick text`:

| You type | It finds |
|:--|:--|
| `/fn \w+_picker` | Lines that match a pattern. It starts with `/` |
| `open -- *.py` | Lines with `open`, only in Python files |
| `open -- src/ !test` | Only in files with `src/` in their path, and without `test` in it |
| `/^import -- *.js *.ts` | Both together |

The patterns are regular expressions as in most languages and in ripgrep, and not those of Vim: `\b` is the edge of a word, and `(a|b)` is `a` or `b`. Each match is inside one line.

## What isn't in the list

- In a project with Git: what Git ignores, unless you had it open. Hidden files such as `.github/ci.yml` are there.
- Elsewhere, and everywhere in your home folder: hidden folders, `node_modules`, `target`, `venv` and `__pycache__`. Hidden files such as `.zshrc` are there, and so is `~/.config`, without what browsers keep in it. On a Mac, `Library`, `Applications`, `Pictures`, `Music` and `Movies` in your home folder stay out too.
- `Ctrl-E` brings all of these, except the folder `.git`.
- For text: files that aren't text, and files over 50 MB. What you have typed but not saved is there, if the text has a name.
- iv shows the 500 best files, and stops after 500 lines of text. Type another word to see fewer, or press `Ctrl-Q` to get all.
- The preview has no colours for files over 1 MB.

## A list of your own

[Building your own picker](own-picker.md) shows how, with one in Lua and one in Blood. For a simple question, `iv.picker.choose` is enough:

```lua
iv.command("branches", function()
  local names = {}
  for name in iv.run({ "git", "branch", "--format=%(refname:short)" }).output:gmatch("[^\n]+") do names[#names + 1] = name end
  local place = iv.picker.choose("Branches", names)
  if place then iv.run({ "git", "switch", names[place] }) end
end, { desc = "Goes to another branch of git." })
```

See also: [Building your own picker](own-picker.md), [Opening and saving files](files.md), [Several windows](windows.md)
