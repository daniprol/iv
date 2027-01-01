<!-- search: pick, picker, fuzzy, find file, open file, telescope, fzf, grep, live grep, ripgrep, search in files, project search, buffers, ls, command palette, ctrl-p, gitignore, everywhere -->
# Finding files and text

Type a few letters of a file, a text or a command, and choose from what iv finds.

Press `Ctrl-P`, type some letters of the file, and press `Enter`.

| You type | To find |
|:--|:--|
| `Ctrl-P` or `:pick files` | A file in the folder where you started iv, or in the [project](projects.md) that you have opened |
| `:pick text` | A line in one of these files |
| `:pick buffers` | A file that you had open since iv started. `Enter` alone goes back to the last one |
| `:pick recent` | [A project or a file](projects.md) that you had open before, also last week |
| `:pick commands` | A command or a key, by what it does |

`:pick files docs` and `:pick text docs` look only in the folder `docs`.

To have a key for each of them, put this in your `init.lua`:

```lua
iv.keymap.set("n", "<Space>/", iv.picker.text, { desc = "Find text in files" })
iv.keymap.set("n", "<Space>b", iv.picker.buffers, { desc = "Go back to a file" })
iv.keymap.set("n", "<Space>:", iv.picker.commands, { desc = "Find a command" })
```

## While the list is open

| Keys | Do |
|:--|:--|
| `Enter` | Opens the selected line of the list |
| `Ctrl-S`, `Ctrl-V` | Opens it in a new window, above this one or next to it |
| `Down`, `Up`, or `Ctrl-N`, `Ctrl-P` | Selects the next one, the one before |
| `PageDown`, `PageUp` | Goes ten lines down or up |
| `Ctrl-F`, `Ctrl-B` | Scrolls the preview |
| `Ctrl-W`, `Ctrl-U` | Deletes a word, or all that you have typed |
| `Escape`, `Ctrl-C` | Closes the list |
| A click, two clicks | Selects, opens |
| The wheel | Goes through the list, or scrolls the preview |

You can type on without waiting. If you press `Enter` before iv has found something, it opens the file as soon as it has.

## What to type

Type one word or several, in any order. All of them have to match.

- **For files, commands and buffers,** the letters of a word can have others between them: `edbl` finds `editor.blood`.
- **For text,** each word has to be in the line as you type it: `fn open` finds all lines with `fn` and `open`.
- **Capital letters** only matter if you type one.

| You type | It matches |
|:--|:--|
| `^src` | What starts with `src` |
| `.md$` | What ends with `.md` |
| `!test` | What doesn't have `test` in it |
| `'main` | The word `main` itself, without other letters between |
| `two\ words` | The words with exactly one space between them |

## What isn't in the list

- Files that Git ignores, and the folder `.git`. Hidden files such as `.bashrc` are there.
- For text: files that aren't text, and files over 50 MB. iv looks in files as they are saved, so it doesn't find what you haven't saved yet.
- iv shows the 500 best files, and stops after 500 lines of text. Type another word to see fewer.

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
