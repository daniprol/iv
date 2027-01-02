<!-- search: lsp, language server, language servers, lspconfig, mason, gopls, rust-analyzer, tsserver, typescript, pyright, ruff, clangd, diagnostics, virtual text, error lens, errors, warnings, lint, go to definition, references, rename, refactor, code action, quick fix, hover, documentation, format, prettier, inlay hints, symbols, outline -->
# Language servers

See mistakes while you type, go to where a name is defined, and rename it in the whole project.

Install the language server for your language, and open a file. Most start at once, and some [ask first](#servers-that-run-code-of-the-project). `:servers` says whether it runs, and how to get one that you don't have.

| Keys | Command | Do |
|:--|:--|:--|
| `K` | `:hover` | Shows what a name means. In Lua for iv, it shows [the help](../start/help.md) for an option or a command |
| `gd`, `Ctrl-]` | `:definition` | Goes to where it is defined. `Ctrl-O` comes back |
| `grr` | `:references` | Lists all places that use it |
| `grn` | `:rename total` | Gives it another name in the whole project |
| `gra` | `:action` | Lists repairs and changes for this place |
| `gri` | `:implementation` | Goes to what implements it |
| `grt` | `:typedefinition` | Goes to its type |
| `gO` | `:symbols` | Lists what this file defines |
| | `:projectsymbols user` | Lists names of the whole project |
| | `:format` | Makes the text tidy. It can do so [each time that you save](settings.md#formatting-a-file-when-you-save-it) |

Names are completed while you type. [Completing names](completion.md) says how.

## Mistakes

What is wrong has a [line under it](themes.md#the-lines-under-mistakes), and a sign at the left of its row. The status line counts errors and warnings. Next to the code, iv says what is wrong:

```text
if (p.paid = 1) return   ✗ Property 'paid' does not exist on
db.save(c)                 type 'Promise<Cart>'.
                         ▲ Expected { after 'if' condition.
const port = "3000"  ✗ A text doesn't fit a number. +1
```

- The line of the cursor shows all its problems, the worst one first. They go away while you type.
- Other lines show only their worst error, and `+1` if there are more.
- `✗` is an error, `▲` a warning and `●` a hint.
- Messages never cover your code. Without room for them, look at the last line of the screen, or press `Ctrl-W d`.

To see more or fewer messages, choose one of these with [`inlineproblems`](../reference/options/language-servers.md#inlineproblems):

```lua
iv.opt.inlineproblems = "errors"  -- errors on all lines, as it is from the start
iv.opt.inlineproblems = "all"     -- warnings and hints on all lines too
iv.opt.inlineproblems = "cursor"  -- only on the line of the cursor
iv.opt.inlineproblems = "off"
```

| Keys | Command | Do |
|:--|:--|:--|
| `]d`, `[d` | `:nextproblem`, `:previousproblem` | Go to the next one, the one before |
| `Ctrl-W d` | `:problem` | Shows the whole messages of the line, and what `gra` would repair |
| | `:problems` | Lists those of all files |

## Renaming in several files

In one file, a name changes at once. If it is in other files too, iv shows you every place before anything is saved, with the old line above the new one:

```text
─ src/cart.ts [+] ─────────────────────────────────────
-   let total = 0
    let sum = 0
─ src/mail.ts [+] ─────────────────────────────────────
-   const text = `You owe ${total}`
    const text = `You owe ${sum}`
```

| You type | iv |
|:--|:--|
| `:wq` | Keeps the new name, and saves all the files |
| `:q!` | Leaves everything as it was |
| `do` | Takes back the change at the cursor, and goes to the next one |
| `]c` and `[c` | Goes to the next change, or the previous one |
| `u` | Takes back the last thing, and in the end the whole rename |

It is a text like any other, so you can also repair a comment on the way. [Editing many files at once](many-files.md) says what else works there. Repairs with `gra` that
change several files are shown in the same way.

## Servers that iv knows

| Language | Get the server with |
|:--|:--|
| Bash | `npm install -g bash-language-server` |
| Blood | It comes with Blood |
| C, C++ | [clangd](https://clangd.llvm.org/installation) |
| CSS, HTML, JSON | `npm install -g vscode-langservers-extracted` |
| Go | `go install golang.org/x/tools/gopls@latest` |
| Java | [jdtls](https://github.com/eclipse-jdtls/eclipse.jdt.ls) |
| JavaScript, TypeScript | `npm install -g typescript`, version 7 or newer. With an older one also `typescript-language-server` |
| Lua | [lua-language-server](https://luals.github.io) |
| PHP | [phpactor](https://phpactor.readthedocs.io), or `npm install -g intelephense` |
| Python | `pip install pyright ruff`. Both work side by side, and each is fine alone: pyright knows names and types, ruff finds other mistakes and [formats](settings.md#formatting-a-file-when-you-save-it) |
| Ruby | `gem install ruby-lsp` |
| Rust | `rustup component add rust-analyzer` |
| Swift | It comes with [Swift](https://www.swift.org/install) |
| TOML | `cargo install taplo-cli --features lsp` |
| YAML | `npm install -g yaml-language-server` |

The program has to be in your `PATH`.

## Change a server, or add one

Put this in your `init.lua`:

```lua
iv.lsp.config("gopls", {
  settings = { gopls = { staticcheck = true } },
})

iv.lsp.config("zig", {
  cmd = { "zls" },
  filetypes = { "zig" },
  root_markers = { "build.zig", ".git" },
})
```

| Name | Is |
|:--|:--|
| `cmd` | The program and its arguments |
| `filetypes` | The languages it is for |
| `root_markers` | Files that show where a project begins. The first one that iv finds above your file counts |
| `settings` | What the server lets you choose. Its own help says what there is |
| `init_options` | The same, for servers that want it at the start |

What you leave out stays as it is. To never start a server:

```lua
iv.lsp.enable("gopls", false)
```

## Servers that run code of the project

Some servers build a project to understand it, and then the project decides what runs on your computer. rust-analyzer, for example, runs its build scripts. So iv asks before it starts such a server.

If you trust the project, type `:trust`. iv remembers it, for this project only. If you don't, do nothing: you can read and change the files as always, only without this server.

These only read the project, so they start at once: the servers for Bash, Blood, CSS, Go, HTML, JSON, Python (pyright and ruff), TypeScript 7 and YAML. All others wait for `:trust`, also those that you add.

`:trust` also allows the project's [settings](settings.md#settings-for-one-project), if it has some.

## Types between the letters

```lua
iv.opt.inlayhints = true
```

Then iv shows the types of variables and the names of parameters inside the line, as if they stood there. Some servers, such as gopls, send them only if their `settings` ask for it.

## When a server doesn't work

1. `:servers` says what each one does: ready, busy, waiting for `:trust`, not installed, or stopped, and why.
2. `:restartservers` starts those of your file again.

A server that crashes starts again by itself, a few times. One that hangs doesn't slow iv down; you only get no answers.

## What iv can't do yet

- It doesn't tell servers about files that change outside iv. `:restartservers` helps.
- A new name for a class doesn't rename its file. The other way round, [imports follow](file-tree.md) when you rename a file in the tree.
- If several servers could answer, the first one does. Problems and repairs (`gra`) come from all.

See also: [Completing names](completion.md), [Your settings](settings.md)
