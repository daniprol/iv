<!-- search: missing, unsupported, not implemented, todo, roadmap, differences -->
# Not in iv, or not yet

What people from Vim and Neovim look for, and what to use instead. The plan for what is coming is in [plan.md](../../plan.md).

## Not yet

| Name | What to do until then |
|---|---|
| Tab pages | Use [windows](windows.md), or [find an open file](picker.md) with `:pick buffers`. The option `bufferline` shows the open files [as tabs](files.md). |
| Sessions | `:pick recent` goes back to a [project or a file](projects.md) that you had open. |
| Spell checking | Nothing yet. |
| Highlight on yank, TextYankPost, vim.hl.on_yank | Nothing yet. |
| Plugins of Neovim | They need the functions of `vim`, which iv doesn't have. See how to [add one for iv](plugins.md), and how to [write one](lua-plugin.md). |

## Never

| Name | Why, and what to use |
|---|---|
| Vimscript | One language is enough. Settings and plugins are written in Lua: see [Your settings](settings.md). |
| Modelines | A file that you open should not change your editor. Use the settings of a project, `.iv.lua`, which iv only reads if you trust them. |
| Swap files | iv saves what you have typed in its own folder and never next to your file. After a crash, `:recover` brings it back. |
| Plugins in Python or Ruby | Each would need its own program. Use Lua, or [Blood](blood-plugins.md) if it has to be very fast. |
| Local leader, maplocalleader | One `<leader>` is enough, because iv has no keymaps for only one buffer. |
| Vi compatible mode | iv behaves like Neovim from the start. |

## Options of Neovim

Delete these from your settings. All [options that iv has](../reference/options/look.md) are in this help too.

| Name | What iv does instead |
|---|---|
| termguicolors, background, syntax | The [theme](themes.md) says it all. |
| swapfile, backup, writebackup | iv never writes anything next to your file. After a crash, `:recover` brings back [what you typed](files.md#if-iv-or-the-computer-crashes). |
| undodir, undolevels, undoreload | iv has a folder of its own for [undo after you close it](files.md#undo-after-you-close-iv), and keeps the last 1,000 steps. `undofile` is on from the start. |
| list, listchars | Not yet. iv can't show blanks and tabs as signs. |
| colorcolumn | Not yet. |
| updatetime | Signs and problems come as soon as they are known. |
| timeout, ttimeoutlen | iv waits for the next key as long as you like, and shows which ones there are. Only a keymap that another one starts with waits for [`timeoutlen`](../reference/options/editing.md#timeoutlen). |
| showmode, showcmd, laststatus, ruler, cmdheight | The status line always shows the mode and the place. |
| foldmethod, foldexpr, foldlevel, foldlevelstart, foldenable, foldcolumn | iv finds [the folds](folds.md) in the code, and all are open at the start. |
| inccommand | `:s` always shows [what it will replace](replace.md) while you type. |
| completeopt, pumheight | The list of [names to complete](completion.md) works the same for everybody. |
| smartindent, cindent, indentexpr | iv knows how code is [indented](indentation.md) in many languages. |
| hidden, autoread, encoding, backspace, compatible, ttyfast, lazyredraw | iv always works as if you had set them the way most people do. |
