<p align="center">
  <img src="art/banner.webp" alt="iv: an old computer with the letters iv on its screen, a bat asleep on top, and a drip that feeds it" width="100%">
</p>

<h1 align="center">iv</h1>

<p align="center">
  <b>The keys of Vim, with the plugins already inside.</b><br>
  Completion, fuzzy search, Git and a terminal work the first time you open it.<br>
  It runs in your terminal, where a file is open in about 5 milliseconds, or in a window of its own.
</p>

<p align="center">
  <a href="https://daniprol.github.io/iv/">Website</a> ·
  <a href="https://daniprol.github.io/iv/docs/">Docs</a> ·
  <a href="https://daniprol.github.io/iv/docs/start/from-neovim.html">Coming from Neovim</a> ·
  <a href="https://github.com/daniprol/iv/releases">Releases</a>
</p>

![iv finds a file by a few letters, completes a name, shows a mistake beside the code, adds the missing import, renames a function in three files, and searches the project](art/readme/code.gif)

## Install

On macOS and Linux:

```sh
curl -fsSL https://github.com/daniprol/iv/releases/latest/download/install.sh | sh
```

On Windows 11, in PowerShell:

```powershell
irm https://github.com/daniprol/iv/releases/latest/download/install.ps1 | iex
```

It asks before it changes anything. `iv update` gets the next version, and `iv uninstall` removes it. [What you need, and what goes where](docs/help/guides/install.md)

Then open a file with `iv notes.txt`, or start `iv` in the folder of your project. Press `Space` and wait, and iv shows what you can press next. `F1` searches the help.

<p><img src="art/tubes.webp" alt="" width="100%"></p>

## Git, from the first change to the push

![iv shows all changes as one text, stages one change and then three files, writes the commit, pushes the branch, and shows the history with its branches](art/readme/git.gif)

- **Review before you commit.** `Space g d` shows all changes as one text that you can edit on the way, in one column or two. `:gitreview main` does it for a whole branch, like a pull request.
- **Stage** a file, one change, or only the lines that you have selected.
- **Solve conflicts.** `]x` goes to the next one. Take one side, the other or both with a key, or see both next to your file.
- **Put commits in order.** Move, join, reword or drop them from a list, and read the history with its branches.
- **Take it back.** `U` brings back changes that you threw away, a deleted branch, or a whole rebase.
- **Work with coding agents.** Write notes on lines and give them all to your agent. One page shows every worktree, and what waits for your review in each.

[All about Git in iv](docs/help/guides/git.md)

## Batteries included

What you would add to Neovim is part of iv. It looks and feels like one program, and `iv update` updates all of it.

| You may have | In iv |
|:--|:--|
| telescope, fzf-lua | `Ctrl-P` for files, `:pick` for text, open files, commands and recent projects, with a preview |
| nvim-lspconfig | [Language servers](docs/help/guides/language-servers.md) that you have start by themselves, and `:servers` says how to get one. Neovim's keys work: `K`, `grn`, `gra`, `grr`, `]d` |
| nvim-cmp, blink.cmp, LuaSnip | Completion while you type, with imports, snippets and parameters |
| nvim-treesitter, textobjects | Colours and folds for 32 languages, and keys such as `daf` for functions and arguments |
| gitsigns, fugitive, lazygit, diffview, git-conflict | [Git](#git-from-the-first-change-to-the-push), as you see it above |
| nvim-tree, neo-tree | [A tree of your files](docs/help/guides/file-tree.md) with `Ctrl-N`. `u` takes back a move or a delete |
| toggleterm | [`:terminal`](docs/help/guides/terminal.md) |
| vim-visual-multi | [Many cursors](docs/help/guides/many-cursors.md): `Q` puts one here, `zqw` one at every word |
| Comment.nvim, vim-sleuth, which-key | `gc`, indentation that follows the file, and a menu when you wait after a key |
| nvim-bqf, quicker.nvim | [Many files as one text](docs/help/guides/many-files.md): `:grep`, then `i`, and edit every place. `:w` saves all files |
| remote-ssh, oil-ssh | [`iv ssh://you@server/file`](docs/help/guides/remote.md), and typing stays fast on a slow line |
| catppuccin, tokyonight, gruvbox and others | [18 themes](docs/help/guides/themes.md), and `:theme` shows each one while you choose |
| lazy.nvim | [`iv.pack.add`](docs/help/guides/plugins.md), with a lock file, and loading when you need it |

Also inside: a preview for Markdown, images, `:s` that shows its result while you type, undo that stays after you close a file, and [`iv ctl`](docs/help/guides/ctl.md), with which scripts and agents use the iv that you have open.

## Settings are Lua

`:settings` opens `~/.config/iv/init.lua`, and `:reload` applies it. Options have Neovim's names.

```lua
iv.opt.relativenumber = true
iv.opt.scrolloff = 8
iv.opt.theme = "tokyonight-night"

iv.keymap.set("n", "<leader>w", ":write<CR>", { desc = "Save" })
iv.keymap.set("n", "<leader>/", iv.picker.text, { desc = "Find text in the project" })

-- Format with the language server on each save.
iv.on("before_save", function(event)
  if event.path:match("%.go$") then iv.cmd("format") end
end)
```

[Your settings](docs/help/guides/settings.md) explains more, and every option is in the help with an example.

## Plugins, in Lua or in Blood

One line gets a plugin from GitHub or any other Git server, and a lock file gives you the same versions on each computer:

```lua
iv.pack.add("your-name/your-plugin")
```

**Lua** is for almost everything. A script waits for a program or an answer without callbacks, and you go on typing meanwhile. This is a whole plugin: it lets you choose a recipe from your `justfile` and runs it in a terminal inside iv:

```lua
iv.command("just", function()
  local result, problem = iv.run({ "just", "--summary" })
  if not result then return print(problem) end

  local recipes = {}
  for name in result.output:gmatch("%S+") do recipes[#recipes + 1] = name end

  local chosen = iv.picker.choose("Run a recipe", recipes)
  if chosen then iv.cmd("terminal just " .. recipes[chosen]) end
end, { desc = "Run a recipe from the justfile" })
```

**Blood** is for the few that have to be as fast as iv itself. [Blood](https://github.com/anomalyco/blood) is the language that iv is written in, and a plugin gets what iv's own parts get: all of Git above is such a plugin. `caps: []` in its package means that it can't touch files, programs or the network, and the compiler checks that.

```blood
namespace words

pub layer Plugin: iv.Plugins needs { iv.Plugins } {
    fn on_key(mut editor: iv.Editor, key: vim.Key) -> bool { iv.Plugins.on_key(mut editor, key) }

    fn on_event(mut editor: iv.Editor, event: iv.Event) -> () {
        match event {
            .Started => editor.add_command("words", "Says how many words the text has.")
            .Command { name: "words", .. } => {
                let text = editor.buffers[editor.current()].text.to_str()
                editor.message = "${text.split_whitespace().len()} words"
            }
            _ => {}
        }
        iv.Plugins.on_event(mut editor, event)
    }
}
```

`iv new-plugin NAME` makes a Lua plugin that works, for you to change. With `--blood`, it makes one in Blood, and `iv build` builds it into your iv.

[Write a Lua plugin](docs/help/guides/lua-plugin.md) · [Write one in Blood](docs/help/guides/blood-plugins.md) · [Build your own picker](docs/help/guides/own-picker.md) · [Build your own page](docs/help/guides/own-page.md)

## Coming from Neovim

Your fingers know iv already. About 3,000 tests press the same keys in iv and in Neovim, and compare what comes out. [This guide](docs/help/start/from-neovim.md) moves your settings, and your Neovim stays as it is. Surround and autopairs are two small files in Lua, and the guide has the line that gets them.

What you should know before: plugins written for Neovim don't run in iv, because they need Neovim's own functions. There is no Vimscript. Tab pages and spell checking aren't there yet. [What to use instead](docs/help/guides/not-in-iv.md)

## Fast

| From start to text on the screen | iv | Helix | Neovim |
|:--|--:|--:|--:|
| A small file | **4.4 ms** | 19.7 ms | 22.0 ms |
| A file of 100 MB | **4.9 ms** | 121.9 ms | 189.6 ms |

iv 0.0.5, Helix 25.07.1 and Neovim 0.13.0, each with small settings, on one of GitHub's computers. Files, programs and language servers work in the background, so your typing never waits for them. We measure every change to iv, so that it stays fast. [How we measure, and more numbers](docs/speed.md)

## Help, and helping

- [The docs](https://daniprol.github.io/iv/docs/) are also inside iv: press `F1`.
- [Tell us](https://github.com/daniprol/iv/issues) what doesn't work, or what you miss.
- [CONTRIBUTING.md](CONTRIBUTING.md) says how to build iv and where everything is. You don't need to know Blood: [Learn Blood with iv](docs/help/inside/learn-blood.md) starts from zero.

[MIT licence](LICENSE). Tree-sitter and its grammars are in `parser/vendor`, each with its own.
