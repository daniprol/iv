<!-- search: neovim, nvim, vim, migrate, switch, move, port, convert, init.lua, init.vim, vim.opt, vim.o, vim.g, vim.keymap.set, vim.cmd, nvim_create_autocmd, nvim_create_user_command, mapleader, lazyvim, kickstart, nvchad, astronvim, updatetime, listchars, lazy.nvim, stdpath, completeopt, difference, timeoutlen, TextYankPost, highlight on yank, vim.hl.on_yank -->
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
| fugitive, for `:Git commit` | [Committing](../guides/commit.md) |
| lazygit and neogit, for a rebase and the commit graph | [Changing commits](../guides/rebase.md) and [the history](../guides/history.md#see-all-commits-with-their-branches) |
| git-conflict, and `:Gvdiffsplit!` of fugitive | [Solving conflicts](../guides/conflicts.md) |
| diffview.nvim | [Reviewing changes](../guides/review.md), also side by side, and [`:gitreview main` and `:gitlog`](../guides/history.md) |
| `nvim -d` and `:diffsplit` | [Comparing two texts](../guides/compare.md), with `do` and `dp` |
| Comment.nvim, mini.comment | `gcc` and `gc`: [Comments](../guides/comments.md) |
| nvim-tree, neo-tree | `Ctrl-N`: [Files in a tree](../guides/file-tree.md) |
| toggleterm | `:terminal`: [Programs in a window](../guides/terminal.md) |
| lazy.nvim, packer | [`iv.pack.add`](../guides/plugins.md) |
| conform.nvim | [Formatting a file when you save it](../guides/settings.md#formatting-a-file-when-you-save-it) |
| which-key | Press a key such as `g` and wait |
| guess-indent, vim-sleuth | iv indents a file [as it already is](../guides/indentation.md) |
| tokyonight, catppuccin and others | `:theme`: [Themes](../guides/themes.md) |
| vim-visual-multi, multicursor | [Typing in many places at once](../guides/many-cursors.md) |

Plugins of Neovim don't run in iv, because they need the functions of `vim`. Two that many people miss at once are there for iv, each in one file: [surround](../../lua/plugins/surround.lua) and [autopairs](../../lua/plugins/autopairs.lua). This gets them, in your shell:

```sh
mkdir -p ~/.config/iv/lua && cd ~/.config/iv/lua
curl -fsSO "https://raw.githubusercontent.com/daniprol/iv/main/docs/lua/plugins/{surround,autopairs}.lua"
```

Then load them in your settings:

<!-- not run: the files have to be there -->
```lua
require("surround")
require("autopairs")
```

## Move your settings

1. Type `:settings`. That opens `init.lua` of iv, in `~/.config/iv`. Your Neovim stays as it is.
2. Type `:vsplit ~/.config/nvim/init.lua` to see your old file next to it.
3. Copy the lines that you want to keep. Change them as the table below says, and leave out the [options that iv doesn't need](#options).
4. Type `:w`. iv runs them at once, and stops at the first line that it doesn't know, and says which one it is, and often why. Delete or repair it, and do this step again.

Moved settings can look like this:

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
| `vim.api.nvim_set_hl(0, "Comment", { italic = true })` | [`iv.theme.add`](../guides/themes.md#italic-and-bold-letters) with `italic = { "comment" }` |
| `vim.api.nvim_create_user_command(name, run, {})` | [`iv.command(name, run, { desc = "..." })`](../reference/lua/iv.md#ivcommand) |
| `vim.api.nvim_create_autocmd("BufWritePost", ...)` | [`iv.on("save", run)`](../reference/lua/iv.md#ivon). There are `open`, `edit`, `before_save` and `save` |
| `vim.api.nvim_create_autocmd("BufWritePre", ...)` | [`iv.on("before_save", run)`](../guides/settings.md#commands-and-events), for example to take away the blanks at the ends of lines |
| `vim.api.nvim_buf_get_lines`, `nvim_buf_set_text` | `buffer:lines`, `buffer:replace`: [Writing a Lua plugin](../guides/lua-plugin.md#the-text) |
| `vim.api.nvim_put`, `nvim_feedkeys` | `iv.api.insert(text)`, `iv.api.press(keys)` |
| `vim.hl.on_yank()` after `TextYankPost` | Nothing. iv does that by itself, and [`copyflash`](../reference/options/look.md) says how long |
| `vim.system`, `vim.fn.system`, `os.execute` | [`iv.run`](../reference/lua/iv.md#ivrun) |
| `os.date("%Y-%m-%d")` | `iv.run({ "date", "+%Y-%m-%d" }).output` |
| `vim.lsp.buf.rename`, `vim.lsp.buf.format` | `":rename<CR>"`, `":format<CR>"`, and so on: [all commands](../reference/commands.md#language-servers) |
| `vim.diagnostic.setloclist` | `":problems<CR>"` |
| `vim.diagnostic.config({ virtual_text = true })` | `iv.opt.inlineproblems = "all"` |
| `vim.lsp.config`, `vim.lsp.enable` | `iv.lsp.config`, `iv.lsp.enable`, with the same tables |
| `{ "ada/surround", keys = "ys" }` of lazy.nvim | [`iv.pack.add("ada/surround", { keys = { "ys" } })`](../guides/plugins.md#loading-a-plugin-when-you-need-it) |
| `require("options")` | The same, from `~/.config/iv/lua/options.lua` |

The modes `x` and `v` are the same. In a keymap, only `desc` counts. iv ignores `silent`, `noremap` and the like, because keymaps in iv are always so. It has no keymaps for only one buffer.

## Options

These have the same name and mean the same: `number`, `relativenumber`, `cursorline`, `signcolumn`, `list`, `listchars`, `colorcolumn`, `scrolloff`, `sidescrolloff`, `wrap`, `linebreak`, `breakindent`, `ignorecase`, `smartcase`, `hlsearch`, `incsearch`, `wrapscan`, `splitright`, `splitbelow`, `expandtab`, `tabstop`, `shiftwidth`, `softtabstop`, `shiftround`, `autoindent`, `textwidth`, `startofline`, `tildeop`, `timeoutlen`, `undofile` and `guifont`. In iv, `undofile` is on from the start. `mouse` is `true` or `false`, and `formatoptions` only has the letters `r` and `o`.

`clipboard` is different: in iv, `y` copies for other programs from the start, and what you delete stays in iv. `iv.opt.clipboard = ""` is how Neovim starts. See [Copying and pasting](../guides/clipboard.md#choosing-what-goes-to-the-clipboard).

Everything else can go. iv often does by itself what such an option is for: `termguicolors`, `updatetime` or `foldmethod`, for example. A few are still missing. [Options of Neovim](../guides/not-in-iv.md#options-of-neovim) says which is which.

## What may surprise you

- **A window doesn't close if its text isn't saved** and no other window shows it. `:close!` throws the changes away.
- **No project can run its own code unasked.** Settings of a project are in `.iv.lua`, and count after [`:trust`](../guides/settings.md#settings-for-one-project).
- **Lua can't block iv.** There is no `os` or `io`. `iv.run` and `iv.fs` wait without holding you up, and a script with an endless loop stops by itself.
- **`:set` counts until you quit,** and for all files. `:setlocal` is only for how a text is indented. What should stay belongs in `init.lua`. `:lua` runs one line of Lua.
- **Vimscript never comes.** What else is missing, for now or for good, is in [Not in iv, or not yet](../guides/not-in-iv.md).

See also: [Your settings](../guides/settings.md), [Using this help](help.md), [Searching](../guides/search.md)
