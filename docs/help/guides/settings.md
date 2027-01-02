<!-- search: format on save, BufWritePre, trailing whitespace, timeoutlen, nowait, init.lua, vimrc, config, configuration, set, options, map, noremap, nnoremap, vim.opt, tabs, spaces, indent, shiftwidth, sw, expandtab, softtabstop, autoindent, tildeop, vim.keymap.set, vim.api, mapleader, leader, exrc, source, reload, live reload, hot reload, change settings without restarting, autocmd, init.vim, preferences, keyboard, shortcuts, keybindings, json, customize -->
# Your settings

Make iv yours with a Lua file, `~/.config/iv/init.lua`. Type `:settings` to open it.

```lua
iv.opt.number = true
iv.opt.tabstop = 4
iv.keymap.set("n", "<C-s>", ":write<CR>", { desc = "Save" })
```

Save it with `:w`, and your settings apply at once. They also run each time iv starts, before you see anything.

If there is a mistake in it, iv tells you the file and the line, and your old settings stay until you repair it. At the start there are no old ones, so what stands before that line counts.

## When you change them

iv runs the file again from the start, so nothing is left of a line that you have deleted. It also does that when another program changes the file, for example if you get your settings with `git pull`, and in every iv that is open. The same goes for your [modules](#more-than-one-file) and for [plugins in a folder of yours](lua-plugin.md).

- **Your files, windows and steps of undo** stay as they are. Language servers only start again if you have changed theirs.
- **What you have changed by hand,** with `:set` or `:theme`, stays too, unless you now write something else about it in the file. To go back to what the file says, type `:reload`.
- **Plugins start again.** A plugin that remembers something forgets it.
- **[Plugins in Blood](blood-plugins.md)** are a part of the program, so they need `iv build` and a new start.

## Options

`iv.opt.name = value` sets an option. Names are those of Neovim. If a value doesn't fit, iv says what would. The [options](../reference/options/look.md) are all in this help, with an example for each.

iv indents each file [as it already is](indentation.md). For new files, you can choose:

```lua
iv.opt.expandtab = true    -- with spaces, and not with tabs
iv.opt.shiftwidth = 4      -- four of them for each step
iv.opt.softtabstop = 4     -- also for the Tab key
```

To try an option without writing it down, type `:set number` or `:set ts=4`. See [Typing commands](command-line.md#change-an-option-for-now).

## Keymaps

This saves the file when you press the space bar and then `w`:

```lua
iv.keymap.set("n", "<Space>w", ":write<CR>", { desc = "Save" })
```

`iv.keymap.set` takes a mode, the keys, and what they do. That can be a command, other keys, or a function:

```lua
iv.keymap.set("i", "jk", "<Esc>")
iv.keymap.set({ "n", "v" }, "<leader>h", "^", { desc = "Go to the first letter of the line" })
iv.keymap.set("n", "<leader>m", function() print("You are in mode " .. iv.api.mode()) end)
```

- **Modes:** `n` normal, `i` insert, `v` all three visual modes, `o` after a key such as `d`, `c` the command line.
- **Keys** are written as in Vim: `<Esc>`, `<CR>`, `<C-s>`, `<S-Tab>`, `<Space>`.
- **Tab is also `<C-i>`**, because many terminals send the same for both. A keymap for one works for the other, until both have one. The same goes for `<CR>` and `<C-m>`, and for `<Esc>` and `<C-[>`.
- **A command** ends with `<CR>`, which is the Enter key. Without it, the command only stands in the last line.
- **`<leader>`** is the space bar. `iv.keymap.set_leader(",")` chooses another key, for the keymaps after it.
- **If one keymap starts like another,** such as `gc` and `gcc`, iv waits a second for the longer one. `iv.opt.timeoutlen = 300` makes that shorter. All other keys work at once.
- Keys in a keymap do what they do in Vim, and start no other keymap. So there is no `noremap`.

## Commands and events

```lua
local function trim(buffer)
  for number = buffer:line_count(), 1, -1 do
    local line, start = buffer:line(number), buffer:line_start(number)
    buffer:replace(start + #line:match("^(.-)%s*$"), start + #line, "")
  end
end

iv.command("trim", function() trim(iv.api.buffer()) end, { desc = "Removes the blanks at the end of each line." })

iv.on("before_save", function(event) trim(event.buffer) end)
```

Now `:trim` works like every other command, and each `:w` does the same first. Events are:

| Event | When |
|:--|:--|
| `open` | A file is open, or was loaded again |
| `edit` | Somebody has changed a text |
| `before_save` | Somebody saves. What you change now is saved with it |
| `save` | The file is saved |

The function gets `event.buffer`, and `event.path`, the path of the file. Before a save, `iv.cmd` works on the text that is saved, also if you don't see it.

## Formatting a file when you save it

With a [language server](language-servers.md):

```lua
iv.on("before_save", function(event)
  if event.path:match("%.go$") then iv.cmd("format") end
end)
```

iv waits for the server, and saves the tidy text. After five seconds it saves the text as it is. With `:wa`, each text gets its turn. `u` takes the tidying back in one step. [Without a screen](headless.md), iv starts no servers, and saves the text as it is.

Many servers use the settings of your project, such as `.clang-format` or `pyproject.toml`. To others, iv says how the file is indented.

For Python, [ruff](https://docs.astral.sh/ruff/installation) formats, because pyright can't. Install it, and write `%.py$` in the lines above.

With [any other program](lua-plugin.md#changing-a-text-before-it-is-saved), it takes a few lines more.

## More than one file

`require("keys")` runs `~/.config/iv/lua/keys.lua`, once. The same folder is the place for a small [plugin](lua-plugin.md) of your own. Those of others come [from Git](plugins.md).

To try something, write it in an empty window and type `:source`. iv runs the text, and you see what `print` shows. `:source file.lua` runs a file.

## Settings for one project

Put a file `.iv.lua` in the folder of the project, and start iv there or [open the project](projects.md). It runs after your own settings.

A script can do everything that you can do, so iv doesn't run such a file before you allow it. Read it with `:e .iv.lua`, and then type `:trust`. What you change in it yourself, in iv, applies when you save it. When another program changes it, iv asks again, and goes on with the old settings until you type `:trust`. `:trust` also lets [language servers](language-servers.md#servers-that-run-code-of-the-project) run code of the project.

See also: [Adding plugins](plugins.md), [Language servers](language-servers.md), [Writing a Lua plugin](lua-plugin.md)
