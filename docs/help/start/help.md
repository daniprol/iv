<!-- search: help, :help, F1, documentation, manual, docs, K, describe, which-key, whichkey, keyhints, tags, helpgrep, man, contents, navigate, close help -->
# Using this help

Press `F1` and type what you look for, in your own words. Everything is here, also without a network.

## Finding something

The words can stand in any order. Questions are fine too: `how do I turn off line numbers`. Names from Vim work too, such as `:set nu`, `CTRL-W v` or `nnoremap`.

| You type | You get |
|---|---|
| `F1`, or `:help` | The search, with a preview of each page |
| `:help tabstop` | The page with this option. This works for commands, keys and Lua functions too |
| `:help wrap lines` | The search, with your words in it |

Start with `option`, `command`, `key`, `function` or `guide` to see only those: `option tab`.

In the search, the arrow keys choose, `Ctrl-F` and `Ctrl-B` scroll the preview, Enter opens the page, and `Esc` closes the search.

## Reading

A page is an ordinary text that you can't change. So you can move, select and copy as everywhere else, and a few more keys work:

| Key | What it does |
|---|---|
| Enter, or `Ctrl-]` | Follows the link under the cursor, or the next one in the line. A click does the same |
| `Ctrl-O`, `Ctrl-I` | Goes back, and forward again |
| `]]`, `[[` | Goes to the next heading, or to the one before |
| `gO` | Shows all pages and the headings of this one |
| `gy` | Copies the example under the cursor, or the next one |
| `q` | Closes the help. Your windows are as they were before |

In a wide window, the contents are on the left. Click on a line to open it.

## Without leaving your text

Press `K` on an option, a command or a function in your settings. A card says what it is, and for options what the value is now. `K` again opens the page, and every other key closes the card.

`:describe` shows the card for a name: `:describe tabstop`, `:describe :write`, or `:describe <C-w>v`.

If you don't remember how a key goes on, press the first one and wait: after `Ctrl-W`, `g` or `z`, a box shows what can come next. `iv.opt.keyhints = false` turns that off.

## Values and keys of your own

The pages about [options](../reference/options/look.md) say what each value is now, and which line of your settings has set it. [Your keymaps](../reference/keys/keymaps.md) lists the keys that you and your plugins have set.

To use an example, copy it with `gy`. Then type `:settings`, which opens the file with your [settings](../guides/settings.md), press `p` to put the example there, and type `:w` and `:reload`.
