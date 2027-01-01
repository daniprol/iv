<!-- search: neovim, nvim, vim, migrate, switch, move, port, convert, init.lua, init.vim, vim.opt, vim.o, vim.g, vim.keymap.set, vim.cmd, nvim_create_autocmd, nvim_create_user_command, mapleader, lazyvim, kickstart, nvchad, astronvim, undofile, updatetime, timeoutlen, listchars, completeopt, difference -->
# Coming from Neovim

Your fingers know iv already. This page moves your settings, and says what is different.

## What stays the same

Motions, operators, text objects, registers, macros, marks, visual block, `.` and counts. About 3,000 tests play the same keys in iv and in Neovim, and compare what comes out. So do windows with `Ctrl-W`, Neovim's keys for language servers (`K`, `grn`, `grr`, `gra`, `]d`), and most commands.

A key that does nothing in iv is on the page [Keys that iv doesn't have](../reference/keys/missing.md), with the reason.

## What you can delete

Most of a Neovim configuration adds what iv has from the start. So begin with an empty file, and not with a copy of yours.

| You may have | In iv |
|---|---|
| telescope, fzf-lua, snacks.picker | `Ctrl-P` and `:pick`: [Finding files and text](../guides/picker.md) |
| nvim-lspconfig, mason | [Language servers](../guides/language-servers.md) start by themselves. `:servers` says how to install one |
| nvim-cmp, blink.cmp, LuaSnip | [Completing names](../guides/completion.md) |
| nvim-treesitter, and its text objects | [Colours](../guides/colours.md), [folds](../guides/folds.md), and keys such as `daf` for [functions and arguments](../guides/code-objects.md) |
| gitsigns | [Git signs](../guides/git.md) |
| which-key | Press a key such as `g` and wait |
| guess-indent, vim-sleuth | iv indents a file [as it already is](../guides/indentation.md) |
| tokyonight, catppuccin and others | `:theme`: [Themes](../guides/themes.md) |
| vim-visual-multi, multicursor | [Typing in many places at once](../guides/many-cursors.md) |

Plugins of Neovim don't run in iv, because they need the functions of `vim`. Three that many people miss at once are there for iv, each one file to copy: [comment](../../lua/plugins/comment.lua) with `gcc` and `gc`, [surround](../../lua/plugins/surround.lua), and [autopairs](../../lua/plugins/autopairs.lua).

## Move your settings

1. Type `:settings`. That opens `init.lua` of iv, in `~/.config/iv`. Your Neovim stays as it is.
2. Type `:vsplit ~/.config/nvim/init.lua` to see your old file next to it.
3. Copy the lines that you want to keep, and change them as the tables below say.
4. Type `:w` and `:reload`. iv stops at the first line that it doesn't know, and tells you which one. Delete or repair it, and do this step again.

Here are the settings of somebody who used this page:

```lua
iv.keymap.set_leader(" ")

iv.opt.number = true
iv.opt.relativenumber = true
iv.opt.ignorecase = true
iv.opt.smartcase = true
iv.opt.scrolloff = 8
iv.opt.splitright = true
iv.opt.splitbelow = true
iv.opt.theme = "tokyonight-night"

iv.keymap.set("n", "<leader>w", ":write<CR>", { desc = "Save" })
iv.keymap.set("n", "<leader>ff", iv.picker.files, { desc = "Find a file" })
iv.keymap.set("n", "<leader>fg", iv.picker.text, { desc = "Find text in all files" })
iv.keymap.set("n", "<Esc>", ":nohlsearch<CR>", { desc = "Take the colour of the search away" })
iv.keymap.set("v", ">", ">gv", { desc = "Indent, and stay in Visual mode" })
iv.keymap.set("n", "<C-d>", "<C-d>zz")
```

## Names

| Neovim | iv |
|---|---|
| `vim.opt.number = true`, `vim.o.number = true` | `iv.opt.number = true` |
| `vim.g.mapleader = " "` | `iv.keymap.set_leader(" ")`. The space bar is the leader anyway |
| `vim.keymap.set("n", "<leader>w", ":w<CR>", { desc = "Save" })` | `iv.keymap.set("n", "<leader>w", ":w<CR>", { desc = "Save" })` |
| `vim.keymap.del("n", "Q")` | `iv.keymap.remove("n", "Q")` |
| `vim.cmd("write")`, `vim.cmd.write()` | `iv.cmd("write")` |
| `vim.cmd.colorscheme("nord")` | `iv.opt.theme = "nord"` |
| `vim.api.nvim_create_user_command(name, run, {})` | [`iv.command(name, run, { desc = "..." })`](../reference/lua/iv.md#ivcommand) |
| `vim.api.nvim_create_autocmd("BufWritePost", ...)` | [`iv.on("save", run)`](../reference/lua/iv.md#ivon). There are `open`, `edit` and `save` |
| `vim.api.nvim_buf_get_lines`, `nvim_buf_set_text` | `buffer:lines`, `buffer:replace`: [Writing a Lua plugin](../guides/lua-plugin.md#the-text) |
| `vim.system`, `vim.fn.system` | [`iv.run`](../reference/lua/iv.md#ivrun) |
| `vim.lsp.config`, `vim.lsp.enable` | `iv.lsp.config`, `iv.lsp.enable`, with the same tables |
| `require("options")` | The same, from `~/.config/iv/lua/options.lua` |

In a keymap, only `desc` counts. iv ignores `silent`, `noremap` and the like, because keymaps in iv are always so. It has no keymaps for only one buffer.

## Options

These have the same name and mean the same: `number`, `relativenumber`, `cursorline`, `signcolumn`, `scrolloff`, `sidescrolloff`, `wrap`, `linebreak`, `breakindent`, `ignorecase`, `smartcase`, `hlsearch`, `incsearch`, `wrapscan`, `splitright`, `splitbelow`, `expandtab`, `tabstop`, `shiftwidth`, `softtabstop`, `shiftround`, `autoindent`, `textwidth`, `startofline`, `tildeop` and `guifont`. `mouse` is `true` or `false`.

Delete these. iv does without:

| Option | Why |
|---|---|
| `termguicolors`, `syntax`, `background` | The [theme](../guides/themes.md) says it all |
| `swapfile`, `backup`, `writebackup` | iv never writes anything next to your file. After a crash, `:recover` brings back [what you typed](../guides/files.md#if-iv-or-the-computer-crashes) |
| `updatetime` | Signs and problems come as soon as they are known |
| `timeoutlen` | iv waits for the next key as long as you like, and shows which ones there are |
| `showmode`, `laststatus`, `ruler`, `cmdheight` | The status line always shows the mode and the place |
| `foldmethod`, `foldexpr`, `foldlevel` | iv finds the folds in the code, and all are open at the start |
| `completeopt`, `pumheight` | The list of names works the same for everybody. `completion = false` turns it off |
| `hidden`, `autoread`, `encoding` | Always on, and always UTF-8 |

These are still missing: `undofile`, `list` and `listchars`, `colorcolumn`, `spell`. Undo ends when you quit iv. If you need something else, press `F1` and type its name: iv says what it has instead.

## What may surprise you

- **A window doesn't close if its text isn't saved** and no other window shows it. `:close!` throws the changes away.
- **No project can run its own code unasked.** Settings of a project are in `.iv.lua`, and count after [`:trust`](../guides/settings.md#settings-for-one-project).
- **Lua can't block iv.** There is no `os` or `io`. `iv.run` and `iv.fs` wait without holding you up, and a script with an endless loop stops by itself.
- **`:set` doesn't exist.** To try a value, type it in an empty window, such as `iv.opt.wrap = false`, and then `:source`.
- **Vimscript never comes.** What else is missing, for now or for good, is in [Not in iv, or not yet](../guides/not-in-iv.md).

See also: [Your settings](../guides/settings.md), [Using this help](help.md), [Searching](../guides/search.md)
