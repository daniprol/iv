# Help inside iv

How people read, search and find their way in iv's documentation without leaving the editor. All of it is built, except where a line says "not built yet". The code
is in `iv/help/`, and the drawing in `view/contents.blood`.

This page replaces the proposal "Documentation Architecture & Reader UX" (version 1.1). [What we changed](#what-changed-from-the-proposal) is at the end.
A claim marked **(tried)** was compiled and run with Blood 0.0.30 on a shared Linux machine with 4 cores.

## What we want

1. **You find it in your own words.** You don't need to know that it's called `tabstop`.
2. **You never get "no help for that".** There is always a closest page.
3. **You don't lose your place,** neither in your code nor in the help.
4. **It knows your settings.** It says what an option is now and which line of Lua set it, and shows your keys rather than the default ones.
5. **Nothing new to learn.** A help page is text in a window. Every Vim key works as everywhere else.
6. **It's instant, and works without a network.**

## What it looks like

```text
 Start here                │ Tabs and indentation
   Welcome to iv           │
   Using this help         │ How wide a tab looks.
   Your settings           │
 How iv looks              │ tabstop
   Themes                  │
   Long lines              │ How wide a tab is, in spaces.
 Reference                 │
   Options                 │ Now        2, set in ~/.config/iv/init.lua line 14
     Tabs and indentation  │ Normally   8
       tabstop             │ Can be     a number from 1 to 32
     Mouse                 │
   Commands                │     iv.opt.tabstop = 4
   Keys                    │
 NORMAL  Help › Options › Tabs and indentation                        5:1   38%
```

- **The status line** says where you are, and how far into the page. It's there anyway, so a page has no line of its own for that.
- **The contents** are one tree, with the headings of the open page inside it. They show when the help window has at least 110 columns. In a narrower window,
  `gO` shows them as a picker. A click opens a page.
- **Lines of text** are at most 80 columns wide, also in a wide window, because long lines are hard to read. Examples are never wrapped.
- **No Markdown signs.** You see headings, links, tables and notes, and not `###` or `[text](file.md)`.

## Three ways in

| You | You get |
|:--|:--|
| press `K` on `iv.opt.tabstop`, `iv.keymap.set` or a command in your `init.lua` | **a card** over the text: what it is, its value now, one example. The next key that isn't for the card closes it. `K` again opens the page |
| press `F1`, or type `:help` | **the search,** with a preview of the page |
| type `:help tabstop` | **the page,** if something has exactly that name. Otherwise the search, with your words in it |

If nothing has the name, a close one is suggested: `There is no option tabstpo. Did you mean tabstop?` Commands and options do the same.

`:describe` shows the card for a name: `:describe tabstop`. With keys it says what they do, and which line set them: `:describe <Space>f`. That is one
command instead of one each for keys, options and commands.

**If you don't know how a key goes on,** press it and wait. After 0.4 seconds a box shows what can come next: after `Ctrl-W`, `g`, `z`, `di`, or the first key of your own
keymaps. Who knows the keys never sees it. `iv.opt.keyhints = false` turns it off.

**People have to know that it's there.** An iv without a file shows `F1  finds help`.

**Where a page opens.** Next to your code if both get 80 columns, and otherwise over the whole screen. `q` closes it, and your windows are as they were.
A file that you open from there shows in the window where you were before.

## Search

One box. You type words, in any order.

- **A name comes first,** then titles and headings, then descriptions, then the text of pages.
- **Each result says what it is:** option, command, key, Lua function, guide. These words can be searched like all others, so `option tab` shows only options. There are
  no signs such as `@opt` to remember.
- **Questions work.** `how do I turn off line numbers` drops the small words and finds `number`.
- **Vim's words work.** Pages list the words that people bring along, such as `noremap` and `vim.keymap.set`. What you type for Vim's help works too: `'tabstop'`, `:w`, `i_CTRL-R`.
- **What iv doesn't have is an answer too.** The page [Not in iv, or not yet](help/guides/not-in-iv.md) lists it, and each row of its tables can be found: `:let` finds
  "Vimscript", and what to use instead.
- **Typing mistakes** lead to the closest names.

When the search opens, iv reads all pages and makes a list of their words, with where they are and how much they say there. Nothing of that is kept in files or done at the start.

| From the key to the picture | Time |
|:--|--:|
| `F1`: read all pages and show the search | 4.4 ms |
| Each letter in the search, with the preview | 1.2 to 1.7 ms |

Measured on a shared Linux machine with 4 cores, 50 rows and 160 columns.

**We measure whether people find things.** `tests/help/searches.txt` has about 400 lines such as `turn off line numbers -> option number`. In nine of ten, the right page has to be among the
first three; now it is in 397 of 409. Whoever looks for something in vain adds a line. This list is the most important test of the help.

## Reading

Keys on a help page. Everything else is Vim as usual: `/`, `n`, `Ctrl-D`, `y`, marks, `gg`.

| Key | Does |
|:--|:--|
| `Enter`, `Ctrl-]`, or a click | Follows the link under the cursor, or the next one in this line |
| `Ctrl-O`, `Ctrl-I` | Back and forward, to the same place on the page. It's the normal jump list |
| `]]`, `[[` | Next and previous heading, as in Neovim |
| `gO` | Contents, as in Neovim |
| `K` on an option, command or function | The card |
| `gy` | Copies the example under the cursor |
| `q` | Closes the help |

We use no key that means something else to a Vim user. `H`, `L`, `t` and `Ctrl-B` keep their Vim meaning.

**To try an example,** copy it, or select it and run `:source`, which works in every Lua text. We have no "run in a sandbox": a script changes the real editor, and a
button that says something else would be a lie.

## How it's built

**A page is a buffer that you can't change.** iv turns Markdown into plain text, and keeps lists of what is a heading, a link or code, with positions. So moving, searching, selecting and copying
work on what you see, and we write no code for them. The other way, a buffer with the Markdown in which `view` hides the signs, would need care in every motion
and every search.

```text
 docs/help/*.md ──► tools/help ──► iv/help/pages/*.blood ──┐
                                                           ├──► Page ──► buffer ──► rows
 options, commands, Lua functions, your keymaps ───────────┘
```

- **It's a folder in `iv`:** `iv/help/`, with `caps: []`, like all features. Blood's package `md` reads the Markdown and has `caps: []` too **(tried: it gives headings, links, tables and quotes
  with their positions)**.
- **The pages are inside the program,** so `iv` stays one file that you can copy to a server. Blood can't put files into a program yet. So a small tool, `tools/help`, writes each page
  as a Blood file with one string. These files are in the repository, so that a fresh clone builds. `tools/check.sh` fails if they are out of date.
  After a change to `docs/help`, run `tools/help/make_pages.py`. 1 MB of pages makes the start 0.15 ms slower **(tried, median of 80 starts each)**.
- **The reference has no files.** iv makes those pages when you open them, from the lists of options, commands, keymaps and Lua functions. That's why they can show your values, and why they
  can't be out of date. Each option belongs to a group, such as "Tabs and indentation", and a group is a page. So no page lists 300 options.
- **Lua functions** describe themselves where they are registered: name, arguments, description. The editor gets this as plain data, so help doesn't know which Lua we use.
- **Who set it.** Options, keymaps and commands from Lua remember the file and the line. We show the last one, not a history.
- **Plugins** can bring pages too (not built yet): a folder `docs/` with the same kind of Markdown. A worker reads them when help opens for the first time, and results show the name of the plugin.

## Writing a page

Ordinary Markdown, as GitHub shows it. No signs of our own.

````markdown
<!-- search: map, noremap, nnoremap, vim.keymap.set, shortcut, hotkey -->
# Keymaps

Give a key a new meaning.

```lua
iv.keymap.set("n", "<Space>w", function() iv.cmd("write") end, { desc = "Save" })
```

> [!TIP]
> `:describe` and a key tell you what the key does now.

See also: [Writing a Lua plugin](../guides/lua-plugin.md), [`timeoutlen`](../reference/options/keys.md#timeoutlen)
````

- **The first line is a comment** with words that people may look for and that aren't on the page. The path is the page's name, its folder is its kind, and the heading is its title,
  so nobody has to write those twice.
- **The first sentence** says what the page is for. Results and cards show it. The same goes for descriptions in the code: the first sentence has to be enough on its own.
- **An example comes early,** and it works. Tests run every Lua example, unless the line above it says `<!-- not run: why -->`.
- **One subject per page,** and rarely more than 150 lines.
- **Links** are normal links to files and headings.

```text
docs/help/
  SUMMARY.md     the contents, in reading order
  start/         welcome, how to use the help; later: your first ten minutes, coming from Neovim
  guides/        how to do one thing: language servers, a Lua plugin, a Blood plugin
  inside/        how iv works, learn Blood with iv (not written yet)
```

`reference/` isn't there, because iv makes it. Pages for people who build iv, such as this one, stay in `docs/`.

**`tests/help` refuses** a link that leads nowhere, a page that isn't in `SUMMARY.md`, a page without a first sentence, an example in Lua that doesn't run, and an option, command or Lua function
without a description.

## The website

The same pages, at <https://daniprol.github.io/iv/docs/>, made by [mdBook](https://rust-lang.github.io/mdBook/). It's one program without Node, has a search, reads `SUMMARY.md`, and knows notes such as
`[!TIP]`. To see them on your computer:

```sh
tools/install_mdbook.sh
tools/help/make_website.py
python3 -m http.server -d website
```

Then open <http://127.0.0.1:8000/docs/>. `make_website.py` also fails if a link leads nowhere. `tools/reference` writes the reference as Markdown, with the normal values. The colours and letters are those of the
front page, in `tools/help/book/night.css`. `.github/workflows/website.yml` puts everything online after each change on `main`, and then reads the published pages in three browsers.

We thought again about a generator of our own, as the proposal wants. For help inside iv we do need a tool, the small one above. HTML, themes and a search in the
browser are a second product, and would not make reading in iv any better.

## What changed from the proposal

| The proposal | Here | Why |
|:--|:--|:--|
| Help must beat the browser; card first, page second; live values; nothing out of date | The same | These are the best ideas in it |
| `DisplayMap` hides Markdown signs | The buffer holds the finished text | `DisplayMap` is gone since RFC 0.4, and Vim keys work on what you see |
| Trigram index, compressed bundle | Look through everything | 0.16 ms for 1 MB |
| `@opt`, `@api`, `@nvim` | The kind is a word like all others | Nothing to learn |
| Sidebar with two modes | One tree | One thing less to switch |
| `H`, `L`, `t`, `Ctrl-B` get new meanings | `Ctrl-O`, `Ctrl-I`, `gO` | They are Vim keys that people use while reading |
| `:describe-key`, `-option`, `-command` | `:describe` | One command finds out what you mean |
| Run in a sandbox | `gy`, and `:source` | There is no sandbox |
| YAML at the top, `[[links]]`, `::: tip` | GitHub's Markdown and one comment | The proposal asks for GitHub's Markdown, and these aren't part of it |
| Reference written to files from comments in the code | Made in the running editor | It can show your values |
| HTML generator in Blood, browser version of iv | mdBook | Not our job |
| | Tests for searches, examples that run, help for plugins, "iv doesn't have this, because", a hint on the empty screen | Missing there |

## Not settled yet

1. Is `q` right for closing? It can't record a macro on a help page then. We think nobody wants to.
2. ~~Proportional letters for help on the desktop.~~ Yes, they are there: part O2 of [desktop-design.md](desktop-design.md#the-parts).
