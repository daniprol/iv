# iv: architecture (version 0.4)

iv is a modal text editor for the terminal and the desktop, written in Blood. This page says what we build and why.
[plan.md](plan.md) says in which order, and [blood-style.md](blood-style.md) says how we write the code.

Version 0.4 replaces version 0.3 after two reviews. The [last section](#what-changed-since-03) lists what changed.
A claim marked **(tried)** was compiled and run with Blood 0.0.30 on a shared Linux machine with 4 cores.

## What we want

1. **It opens instantly.** You edit a settings file with iv because nothing is faster to start.
2. **Your fingers already know it.** Everything that people use to edit in Vim and Neovim works the same.
3. **It is easy to make yours.** Settings and most plugins are Lua. Plugins that need speed are Blood.
4. **It never makes you wait, and never loses your work.**
5. **You can learn Blood from it.** A Python or JavaScript developer can open any file and follow it.

If two of these pull in different directions, the earlier one wins, with one exception: a speed trick that makes code harder
to read needs a benchmark that shows the difference.

### What we leave out

- **Vimscript**, so also `:let`, `:function`, autoload files and `.vimrc`. Commands for editing stay: `:s`, `:g`, `:norm`,
  ranges, `:sort`, `:!`.
- **Vi compatibility** and options that only exist for old terminals or old scripts.
- **Swap files, `netrw`, printing, encryption, menus, modelines**, and plugin hosts for Python or Ruby.
- **Running Neovim plugins unchanged.** They need Neovim's `vim.*` functions. We make porting easy instead: similar names
  where the idea is the same, and a guide.
- **In the core:** debuggers, tool installers, AI chat, GitHub and GitLab. Plugins can add them.

## The whole picture

```text
   keys, mouse                                          files, programs, language servers
        |                                                            ^
        v                                                            |
 +--------------+     +------------------------------+     +-------------------+
 | term, window | --> |  iv: the editor              | --> | workers           |
 | the two      |     |  buffers, windows, commands, |     | everything slow,  |
 | frontends    | <-- |  options, keymaps            | <-- | on other threads  |
 +--------------+     +------------------------------+     +-------------------+
        ^  rows to draw     ^         ^          requests out, replies back
        |                   |         |
    +------+           +--------+  +------------+
    | view |           | script |  | plugins    |
    +------+           | Lua    |  | Blood      |
                       +--------+  +------------+
```

One loop on one thread owns everything that can change:

1. A key, a mouse event or a reply comes in.
2. The editor changes its state. It can't open files or start programs. What it needs, it writes in a list of **requests**.
3. The loop hands the requests to the workers, and the frontend draws.
4. A worker answers later with a **reply**, which is step 1 again.

So there are no locks around the editor, and a test needs no screen, no files and no waiting: it presses keys, looks at the
state, and looks at the requests.

## The packages

Blood's packages are also walls. `caps: []` in a manifest means that the package can't touch files, the network, the clock or
programs, and the compiler checks that.

| Package | Job | Uses | May touch |
|:--|:--|:--|:--|
| `edit` | Text, changes, selections, marks, undo | | nothing |
| `patterns` | Vim's search patterns, for `/` and `:s` | `edit` | nothing |
| `vim` | Modes, motions, operators, registers, `:` commands | `edit`, `patterns` | nothing |
| `iv` | The editor: buffers, windows, options, commands, events | `edit`, `vim`, Blood's `fuzzy`, `syntax` and `md` | nothing |
| `view` | Which rows are visible and how they look: wrapping, folds, colours | `edit`, `iv` | nothing |
| `script` | Lua. The only package that knows which Lua we use | `edit`, `vim`, `iv`, luna | nothing |
| `parser` | Texts as trees, and what to look for in them. With C code, for Tree-sitter | | nothing |
| `rpc` | Questions and answers between programs, as JSON | | nothing |
| `lsp` | What iv and a language server say to each other, without starting one | `edit`, `rpc` | nothing |
| `workers` | Files, programs, search, diffs, parsing | `edit`, `vim`, `iv`, `lsp`, `rpc`, `parser`, Blood's `walk`, `fuzzy`, `diff`, `image`, `pty` and `vt` | files, programs, clock |
| `term` | The terminal frontend | `view`, `iv`, Blood's `tui` | the terminal |
| `window` | The desktop frontend | `view`, `iv`, `desktop`, Blood's `ui` | the screen |
| `desktop` | What Blood's `ui` doesn't have yet: the menu of a Mac, dropped files, notifications. With Objective-C code | Blood's `ui.desktop` | the system |
| `git_tools` | A Blood plugin that comes with iv, in `plugins/` | `edit`, `vim`, `iv`, Blood's `diff` | nothing |
| `main_loop` | What both programs do between two pictures | `iv`, `script`, `workers`, `git_tools` | files, programs |
| `app`, `app_window` | `main`: puts the parts together | all of them | all of it |
| `web` | iv in a web page, with files in memory | `view`, `iv`, `script`, `workers`, `parser` | the page |

Everything else is a folder inside one of these. A new package needs
a reason like "other permissions" or "other C code", not "it's a different subject".

**Two programs.** The desktop frontend links against graphics libraries. `iv` in the terminal must start without loading them,
so `iv-window` is a program of its own, and `iv --window` starts it.

**How iv starts.** One command, and the terminal is the normal case, since that is where people type it:

| You type | You get |
|:--|:--|
| `iv notes.txt` | iv in the terminal |
| `iv --window notes.txt` | iv in a window. The menu of the desktop and the file manager start the same |
| `iv --headless -c '%s/a/b/' -c w notes.txt` | iv without a screen, for scripts and tests |
| `iv ssh://ada@web/srv/app` | The files of another computer, through SSH: [remote.md](remote.md) |
| `iv ctl open notes.txt` | The file in an iv that is already open |

**The name `iv` is the public API.** A Blood plugin writes `iv.Editor` and `iv.Plugins`, and a Lua plugin writes `iv.opt`.
Blood has no imports, so a package name is part of every call. Names stay short, and no package has the name of an obvious
variable: a parameter called `editor` would hide a package called `editor` **(tried, it is an error)**.

## Text

**A text is a list of pieces of at most 16 KB.** Typing changes one piece. Each piece knows in which line it
starts, so finding a line takes a few steps, however long the text is. **(tried)**

| File | Load | Type one letter, with undo and 1,000 marks | Find a line | Copy everything |
|:--|--:|--:|--:|--:|
| 1 MB | 0.5 ms | 3 µs | 0.2 µs | 0.4 ms |
| 10 MB | 4 ms | 3 µs | 0.4 µs | 2 ms |
| 100 MB | 41 ms | 12 µs | 2 µs | 53 ms |

Version 0.3 wanted a tree that shares its nodes between copies, as Zed has, because copies for workers then cost nothing. We
tried that as well. Edits are about as fast. But Blood makes you release shared values by hand, and that spreads: the buffer,
the editor, the Lua machine and every test would have to release things too. A list of pieces is an ordinary value, and needs
about 100 lines. Nothing outside `edit` knows about the pieces, so a tree can replace them if a benchmark asks for it.

**Workers follow along.** A worker that needs the text of a buffer gets one copy when the buffer opens, and then every edit.
Tree-sitter and language servers want to hear about edits anyway. Nothing is copied per key.

**Words we use**

- A **position** is a number of bytes from the start of the text. Lines and columns are worked out when somebody asks.
  Lines count from 0 in the code and from 1 on the screen.
- A **change** replaces a range by a text. An **edit** is a list of changes that happen together, such as typing with ten cursors.
  The changes are sorted, don't overlap, and all use positions from before the edit. Applying an edit gives the edit that
  undoes it, which contains the deleted text.
- A **selection** goes from an anchor to a head. A cursor is a selection with both in one place. A window has one or more, always.
- A **mark** is a position that moves along with the text. Diagnostics, folds, signs, and jumps are marks with something attached.
  The buffer moves them with each edit, so they are never out of date, and forgets them when their line is deleted. Each has a
  name, and the feature that it belongs to keeps the rest. Each has a side: whether text that is typed exactly
  there goes before or after it.
- A **revision** counts the edits of a buffer. A worker's reply says which revision it saw. If the buffer has moved on, its
  positions are moved through the edits since then (`buffer.position_now`), or the reply is dropped. The buffer remembers
  what the last 1,000 edits did to positions, without their text.

**Undo** is a tree of steps, each with one edit and the selections from before it. All that is typed until Escape is joined into
one step. The steps are saved with the file, in a folder next to the recovery files, so undo still works after you close iv. They only
count if the file is exactly as iv saved it.

**Files as they are.** The text in memory is always valid UTF-8 with `\n`. We remember what the file had: encoding, byte order
mark, `\r\n`, a last line without newline. Saving writes it back the same way. A file with bytes that we can't read opens
read-only, and only `:w!` overwrites it.

## Vim

This is the biggest part of the work, and the reason why people can switch.

`vim` is a package without windows, files or a screen. It gets a key, a buffer and the selections, and changes them. What is
not about text comes back as an outcome, such as "run the command `write`".

The grammar of Vim is small, and the code shows it: **count, operator, count, motion**. Motions and text objects answer a range.
Operators do something with a range. Each motion is one function and one line in a table, so `d`, `c`, `y`, `gu` and every new
operator work with all of them.

**With several cursors,** each cursor does what it would do alone, and overlapping selections become one. Registers keep one text
per cursor, so that a paste gives each cursor its own. Neovim 0.13 also has multiple cursors: where a key has a meaning there,
we give it the same one unless we write down why not.

**Real Neovim is the judge.** A test case is a text, some keys, and the text, cursor and registers afterwards. The expected part is
written by Neovim itself, not by us. Differences that we want are in a list, each with a reason.

## From state to screen

`view` turns a window of the editor into **rows**: pieces of text with a tone such as `.Keyword` or `.Selected`. Steps, each a
plain function that can be tested alone: take the visible lines, hide folds, add inlays such as type hints, put tabs on their
stops, wrap, insert blocks such as a deleted line of a diff.

Wrapping depends on the width of letters, which only a frontend knows. So the frontend passes a function that measures: cells
in the terminal, points on the desktop. That keeps proportional fonts possible.

Only visible lines are ever worked on, so the cost depends on the size of the window and not on the file. We start without
any cache. If a cache becomes necessary, it belongs in `view`.

**Terminal.** `view` says what is on the screen, also for status lines and boxes, so that both frontends show the same. Blood's `tui` knows
the terminal: it reads keys, and sends only the cells that have changed. We run our own loop around it **(tried)**, since it also has to deal with replies, scripts and plugins.

**Desktop.** Blood's `ui` draws with the graphics card. Its editor widget is not meant for a code editor, so we draw our own text
surface. A `ui` window takes 100 to 300 ms to open, and iv adds less than 10 ms to that: [window-speed.md](window-speed.md) has the numbers.

## Lua

**Settings are a Lua file**, `~/.config/iv/init.lua`. We use [luna](https://github.com/daniprol/lua.blood), Lua 5.1 written in
Blood. Blood's own package `lua` has no coroutines, no `require`, and no line numbers in errors. If luna lacks something, we add it
there. We can still [change our mind](#changing-the-lua).

```lua
iv.opt.number = true
iv.keymap.set("n", "<leader>f", iv.picker.files, { desc = "Find a file" })

iv.on("before_save", function(event)
  if event.path:match("%.go$") then iv.cmd("format") end
end)

local text = iv.fs.read("notes.txt")   -- looks like waiting, but the editor goes on
```

- **Each call lends the editor to Lua** **(tried)**: `engine.run(mut editor, ...)` moves the editor into the Lua machine, runs the script and
  moves it out again, also after a mistake. The text isn't copied. So a Lua function changes the editor directly, and nobody else has to
  know that there is a Lua machine. What a script causes, such as events for plugins, happens after it is done.
- **Nothing in Lua blocks.** Functions that take time pause the script, which is a coroutine, and make a request. The reply resumes
  it. Every call has a time limit of one second, and a script that hits it stops with a message and a line number.
- **Settings run before the first picture,** so that colours and line numbers don't jump. In a program with the text, a Lua script,
  a plugin and a worker, the first text was on the screen after 3 ms, script included **(tried)**. If `init.lua` takes longer than
  its budget, iv draws first and goes on afterwards.
- **Settings apply when you save them.** They run again from the start, in a second Lua machine beside the first one. The editor gets what
  they set only when they are through, and if they have a mistake, it goes on with the old ones. So nobody ever types or sees something
  with half of their settings: `iv/setup.blood` and `script/again.blood`.
- **We use the same API.** The default keymaps are a Lua table, or data that looks like one. Every command has a name, and keymaps,
  the command line, Lua and Blood plugins all run commands by name.
- **Lua is for decisions, Blood for loops.** Scripts say what to do; matching, colouring and searching are functions of iv that they
  call. luna is about as fast as the original Lua, and far slower than LuaJIT on arithmetic.
- **Plugins are trusted**, as in Neovim: what you install can read your files. A project's own `.iv.lua` only runs after you
  have allowed it, and again after another program changes it.
- **Projects are not.** A language server that runs code of the project, such as rust-analyzer, starts only after `:trust`. `workers/servers/trust.blood` has the list of those that only read.

### Changing the Lua

Only the package `script` knows which Lua we use. Three rules keep it that way, and `tools/check.sh` checks the first two:

- No other manifest names `luna`, and no public function or field of `script` has a type of luna in it. The rest of iv sees an `Engine`,
  the editor, and texts **(tried)**.
- Only the folder `script/lua` talks to luna: making the machine, turning values into Blood and back, and registering functions.
  What the functions behind `iv.*` do is in `script/api`, in ordinary Blood with ordinary types. `script/engine.blood` decides what
  runs when, and doesn't know luna either.
- The tests of the Lua API are Lua scripts. They would test another Lua in the same way.

Going to Blood's `lua` would then change `script` and nothing else in iv. What it would cost today:

| Missing there | What that means |
|:--|:--|
| Coroutines | `iv.fs.read` and the like need a callback, so **plugins that wait have to be rewritten** |
| `require` | We write it ourselves |
| File and line in errors | Mistakes in `init.lua` are hard to find, unless we add it |
| Objects of ours (userdata) | We imitate them with tables |
| Speed | 2 to 17 times slower, by luna's own benchmarks |

Only the first would hurt users. So it makes sense once Blood's package has coroutines, or if we add them there.

## Blood plugins

For plugins that need speed. Most don't, and should be Lua.

```blood
namespace words

pub struct Settings { pub reply: str = "wow" }

/// Types a word when you press `!`, and counts how often.
pub layer Plugin(settings: Settings): iv.Plugins needs { iv.Plugins } {
    let uses: std.sync.Mutex<u64> = std.sync.Mutex.new(0u64)

    fn on_key(mut editor: iv.Editor, key: vim.Key) -> bool {
        if key.name != "!" { return iv.Plugins.on_key(mut editor, key) }
        uses.with { mut count => count += 1 }
        editor.insert(settings.reply)
        true
    }

    fn on_event(mut editor: iv.Editor, event: iv.Event) -> () {
        match event {
            .Started => editor.add_command("words", "Shows how often words has typed something.")
            .Command { name: "words", .. } => editor.message = "${uses.with { count => count }} times"
            _ => {}
        }
        iv.Plugins.on_event(mut editor, event)
    }
}
```

- **A plugin is a `layer` around the next plugin** **(tried, with settings and state)**. It does its part and calls the next one, or not.
  Blood has no list of values of different types, which the trait in version 0.3 needed.
- **`caps` in the manifest says what it may touch,** and the compiler holds it to that. `caps: []` can change texts and nothing else.
- **`iv build`** runs your settings without a screen to find the plugins in Blood, adds them to a copy of iv's source, and builds your own
  iv. That needs Blood and Clang on your computer, and takes a few minutes. iv in a window gets them too. So there is one list of plugins, one lock file and one way to
  update for both languages.
- **We build Git signs on this API.** If they need something that plugins don't have, the API is not good enough.
- **Two functions, `on_key` and `on_event`.** `Event` is an enum, and a plugin looks at the cases that it cares about. So a new event
  costs plugins nothing, and doesn't break them.
- **Commands of a plugin** are a name and a description. Running one is an event, so that the code for it can use the state of the plugin.

## Slow work

Rule: **the main loop never waits.** Not for a file, a program, a lock or a full channel.

- Workers start once and live as long as iv. Each waits for jobs on a `Channel`, answers on another, and wakes the loop **(tried)**.
  Starting a task per job looks simpler, but Blood refuses to change a text while a task may still read it **(tried)**.
- A newer job makes an older one useless. The worker looks whether something newer is waiting before it starts, and in between.
- Anything outside iv has a time limit.

| Worker | Does |
|:--|:--|
| files | Reading, saving, recovery files, watching for changes by others |
| syntax | Tree-sitter: keeps its own texts and trees |
| servers | Language servers: one thread for all. It never waits for any of them, so one that hangs costs nothing |
| search | File lists, matching, grep |
| changes | Diffs against Git |
| programs | Filters, formatters, `git`, commands from plugins |

**Saving is atomic:** write a new file, flush it, rename it over the old one, and keep permissions and links. **Recovery:** while you type,
iv writes the edits to a recovery file every second. After a crash it offers them. **Files that change on disk** reload by
themselves if you have no edits, and ask if you do.

## Colours and structure

1. **First picture:** Blood's package `syntax` colours 13 languages line by line, without a tree and without waiting. That covers JSON,
   YAML, TOML and shell, so settings files have colours at once.
2. **A moment later:** Tree-sitter, for exact colours, folds and text objects such as "this function". A worker has its own
   copy of the text and follows the edits. It only colours what a window shows, and some lines above and below.
3. **While you type:** the colours move along with the text until the worker has answered, about 10 ms later in 1 MB of TypeScript.

The preview of the picker gets its colours in the same two steps. There, the worker reads a text once and keeps no tree of it.

**Indentation** needs no tree. Code is incomplete while somebody types it, and a new line can't wait for a worker. So Vim's keys look at
the line above, with a small table for each language that says what opens and what closes a block. Tabs or spaces, and how many, iv
finds out from the file.

Only `=` asks the worker, because it indents code that is there already, and one key may wait 20 ms. The tree says which block a line
is in. A line that goes on with a statement keeps its distance to it, and so does everything that we don't understand: `=` must never
make code worse. For the same reason it does nothing after a syntax error, until the next block.

We bind the C library of Tree-sitter in the package `parser`. Blood's own `tree_sitter` has no full error recovery and only one of the
external scanners, and code that you are typing is always full of errors. Blood's version can replace the
C one later.

iv has 32 languages inside. Small ones cost little, so those of settings files are all there. Kotlin, C#, SQL and
Swift are missing, because their tables are so large: 3, 6, 13 and 17 MB. They were meant to be downloads, as libraries that iv opens
while it runs. That doesn't work on Linux: iv is one file that runs on every system, and such a file can't open libraries. A download
would have to be a small program of its own, which iv asks like a worker.

Each language is one file in `parser/languages`, with queries that say what gets which colour, what folds, and what a function is.
The C code of the grammars, 103 MB of tables that a program has written, is in `parser/vendor`. It makes the program about 16 MB
larger.

The grammar for Blood doesn't know all of Blood 0.0.30. So Blood gets its colours from `syntax`, and only folds and text objects from
the tree. For `=`, iv counts the brackets of Blood.

## Built in, or a plugin

| Built in | A plugin |
|:--|:--|
| Tree-sitter, language servers, completion | Debuggers |
| Picker for files, text, buffers, symbols, help | Installing tools and servers |
| Git: signs, reviews, commits, branches, conflicts ([git-design.md](git-design.md)) | GitHub and GitLab |
| The files of a project as a tree | Jump labels, surround and other motions |
| Which-key popup, `:describe` | Themes beyond those that many people use |
| Package manager for Lua plugins | AI chat and ghost text |
| A terminal | Dashboards, animations |

**`iv.pack`** installs Lua plugins with the `git` program, writes the exact versions in a lock file, and loads a plugin when its key, command
or file type is used for the first time. The table with those triggers is in Blood, so a plugin that waits costs almost nothing.

**Changing files.** Before the tree renames or deletes several files, iv shows the list: these get renamed, these get deleted.

## Later

We keep these in mind, but don't build for them yet.

- **An agent's proposal as one text.** Editing the results of a search in ten files at once is done, see [many-files.md](many-files.md). It's a buffer with
  copies of lines that follow their files. Windows still show one buffer each.
- **Agents.** A program drives iv with `iv ctl open`, `iv ctl diff` and `iv ctl diagnostics --json`. That is [built](iv-ctl.md). `:gitreview`
  shows [what an agent has written](agent-edits.md) in such a buffer. After that, iv can speak the Agent Client Protocol.
- **Remote.** `iv ssh://host/path` is there: the editor stays on this computer, and only the workers run on the other one, through the program `ssh` that somebody
  has set up already. So no key waits for the line, and a broken connection takes no text with it. [remote.md](remote.md) says why this is better than what
  we had planned here, to run all of iv there. A browser can talk to the same workers later.
  We don't start with QUIC: Blood's package wraps C libraries, and its clients can't move between networks yet.

## Speed

These are limits that the build checks. A change that breaks one doesn't get merged.

| What | Limit |
|:--|--:|
| Terminal, small file, with settings: start to first picture | 10 ms |
| Desktop, the same: what iv adds to the time of an empty window | 10 ms |
| Desktop: what iv does for a key or a step of scrolling, 1 MB file | 4 ms, 99 of 100 |
| Terminal, file of 100 MB: first screen | 10 ms |
| Terminal, file of 100 MB: you can edit | 100 ms |
| A key until the new picture is written, 1 MB file with Tree-sitter | 2 ms, worst of 1,000 |
| 50 Lua plugins that wait to be used | 1 ms more at start |
| `:help`, first time: until you can type | 10 ms |
| Help search, 1 MB of pages: a letter until the new results | 2 ms |
| Memory with one small file | 30 MB |

To show a huge file at once, iv reads the first part, draws it, and loads the rest before you can change anything.

We also measure Neovim, Helix and Zed in the same way and publish the numbers, including those where we lose.

## Tests

- **Given a text and keys, this is the result.** Most tests are this, one line each.
- **Random edits** compare the list of pieces with a plain string, and check that undo brings back every byte.
- **Neovim as the judge** for everything in `vim`.
- **Simulated disks** from Blood's `std.sim` cut the power at every step of saving.
- **Pictures:** both frontends draw into memory, and tests compare rows.
- Tests never sleep and never use the real network.

## Documentation

Help inside iv has to be better than a browser tab. You find a page in your own words, every result has a preview, and a page shows your values and your keys.
`K` shows a card first and the page second. [help-design.md](help-design.md) describes it.

Pages for users are Markdown in `docs/help/`. They are part of the program, and an existing tool, mdBook, makes the website from the same files.
Every option, command and Lua function has its description in the code, next to its definition. iv makes the reference from these descriptions, along with the current
value and the line of Lua that set it.

## What changed since 0.3

| 0.3 | 0.4 | Why |
|:--|:--|:--|
| `SumTree` for everything | A list of pieces; sorted lists for marks | As fast in our test, and far easier to read |
| Free snapshots for workers | Workers keep a text and follow the edits | No sharing, so nothing to release by hand |
| Remapping anchors through a log | Marks that the buffer moves | Nothing to clean up |
| `IvPlugin` trait | Layers around `service iv.Plugins` | The trait can't be written in Blood |
| Blood's `lua` | luna behind `script` | Coroutines, `require`, line numbers |
| Lua in week 11 | Lua in the first version | Customizing is a main goal |
| First picture before Lua | Settings first, with a time limit | Nothing jumps, and it costs almost nothing |
| Wrapping in the core | `view` wraps with the frontend's measure | Proportional fonts |
| QUIC, "pure Blood" | SSH first, much later | The package is C |
| 13 packages, 3 apps | 10 packages, 2 more later | Walls where permissions differ |
| Own generator for the docs | An existing tool for the website, a reader inside iv | HTML is not our job, [reading in iv](help-design.md) is |
| "Modal FSM" | A package, a grammar and Neovim as the judge | It's the biggest part |
| Weeks | A "done when" for every step | Honest about what we know |

## Open questions

1. How fast does a `ui` window open on a real Mac? On virtual machines it is 100 to 300 ms, nearly all of it outside of iv
   ([window-speed.md](window-speed.md)). If it can't feel instant, does a window that stays ready in the background help?
2. How many languages can we put inside iv before the program is too large to start fast?
3. Should the lines of the default keymaps be Lua, which everyone can copy, or Blood data, which starts faster? We measure it.
4. ~~Does every event need its own function in `iv.Plugins`, or one `on_event` with an enum?~~ One `on_event`. With a function for each,
   every new event would break every plugin.
