<!-- search: telescope, fzf-lua, snacks, extension, finder, sorter, previewer, entry_maker, attach_mappings, actions, custom picker, list, menu, select, vim.ui.select, api, plugin, live, async, git log -->
# Building your own picker

Let people find anything by a few letters: commits, notes, songs, or what a program answers.

You say where the items come from and what happens with the chosen one. iv does the rest: the search, the list, the preview and the keys.

```lua
iv.command("notes", function()
  iv.picker.open({
    title = "Notes",
    items = { { text = "Shopping", path = "~/shopping.md" }, { text = "Ideas", path = "~/ideas.md", line = 12 } },
  })
end, { desc = "Opens one of my notes." })
```

An item with a `path` needs nothing else. iv shows the file, and `Enter`, `Ctrl-S` and `Ctrl-V` open it.

For a simple question, `iv.picker.choose(title, items)` waits for the answer and gives you the place of the chosen item, or `nil` after Escape.

## A real one in Lua

This one lists all commits of Git, with what each of them has changed. `Enter` types the name of the commit, and `Ctrl-O` checks it out. Put it in `~/.config/iv/lua/commits.lua`,
and `require("commits")` in your `init.lua`:

```lua
-- All commits of git, with what each of them has changed.
--
--   :commits      opens the list
--   Enter         types the name of the commit
--   Ctrl-O        checks it out

local function read_commit(line)
  local name, title, about = line:match("^(%S+) (.*)\t(.*)$")
  return { text = title, detail = about, name = name, filetype = "diff" }
end

-- Runs git, and shows what it says if something goes wrong.
local function git(arguments, options)
  local result, problem = iv.run({ "git", unpack(arguments) }, options)
  if not result or result.code ~= 0 then print(problem or result.error_output) end
  return result
end

iv.command("commits", function()
  iv.picker.open({
    title = "Commits",
    items = function(give)
      git({ "log", "--format=%h %s%x09%an, %ar" }, {
        on_lines = function(lines)
          local commits = {}
          for i, line in ipairs(lines) do commits[i] = read_commit(line) end
          return give(commits)
        end,
      })
    end,
    preview = function(commit) return git({ "show", "--stat", "--patch", commit.name }).output end,
    choose = function(commit) iv.api.insert(commit.name) end,
    keys = {
      ["<C-o>"] = { function(commits) git({ "switch", "--detach", commits[1].name }) end, desc = "Check out" },
    },
  })
end, { desc = "Finds a commit by its title, its author or its age." })
```

The list is there as soon as Git has written the first lines. In a project with 100,000 commits you can type while the others come.

## What you can say

| Name | What it is |
|:--|:--|
| `title` | Stands above the list |
| `items` | A table of items, or a function that gives them. It gets a function, here `give`, and can call it as often as it likes |
| `search` | Instead of `items`: a function that finds the items itself. It gets the query and `give`, each time that somebody types. iv shows what it finds in the same order |
| `choose` | What to do with the chosen item. It gets the item and the query, once for each marked item. Without it, iv opens the file of the item |
| `preview` | A function that answers a text for an item. Or `true`, if the items come from a function and have a `path` or a `preview` |
| `keys` | More keys, each with a function and a description. The function gets a table: the selected item, or all that somebody has marked with `Tab` |
| `query` | What is typed already when the list opens |

An item is a text, or a table. iv looks at these names, and you can add others for yourself:

| Name | What it is |
|:--|:--|
| `text` | What the list shows. Without it, the `path` |
| `detail` | Stands behind it, less visible. The query looks here too |
| `path`, `line`, `column` | A place in a file. Lines and columns count from 1 |
| `preview` | A text for the preview |
| `filetype` | The language of the preview, for its colours, such as `diff` or `lua`. With only a `path`, iv knows it from the file |

All these functions can [wait](lua-plugin.md#waiting), for a program or for a file. If somebody types on or goes to another item, iv ends what isn't needed any more, and stops its program.
`give` answers `false` when iv has enough, and a function for `on_lines` that answers `false` stops its program. That is why the example above returns what `give` answers.

`Escape`, `Enter`, `Tab`, `Ctrl-Q`, `Ctrl-L` and the [other keys of the list](picker.md#while-the-list-is-open) do the same in every picker, so you can't change them. `Ctrl-Q` needs items with a `path`.

## Searching with a program

With `search`, a program does the work for each query, and iv doesn't sort or filter:

```lua
iv.command("livegrep", function()
  iv.picker.open({
    title = "Grep",
    preview = true,
    search = function(query, give)
      if query == "" then return end
      iv.run({ "git", "grep", "-nIF", "-e", query }, {
        on_lines = function(lines)
          local found = {}
          for i, line in ipairs(lines) do
            local path, number, text = line:match("^(.-):(%d+):(.*)$")
            found[i] = { text = text, detail = path, path = path, line = tonumber(number) }
          end
          return give(found)
        end,
      })
    end,
  })
end, { desc = "Searches with git grep." })
```

## The same in Blood

A [plugin in Blood](blood-plugins.md) hears of events instead of giving functions. This one lists the files that Git sees as changed. `Enter` opens one, and `Ctrl-A` stages it:

```blood
namespace changed

/// What we wait for, by number. Every plugin hears of all pickers and programs.
@derive(Copy)
priv struct State { picker: u64 = 0, list: u64 = 0, listing: u64 = 0 }

pub layer Plugin: iv.Plugins needs { iv.Plugins } {
    let state: std.sync.Mutex<State> = std.sync.Mutex.new(State {})

    fn on_key(mut editor: iv.Editor, key: vim.Key) -> bool { iv.Plugins.on_key(mut editor, key) }

    fn on_event(mut editor: iv.Editor, event: iv.Event) -> () {
        state.with { mut state => hear(mut state, mut editor, event) }
        iv.Plugins.on_event(mut editor, event)
    }
}

priv fn hear(mut state: State, mut editor: iv.Editor, event: iv.Event) {
    match event {
        .Started => editor.add_command("changed", "Lists the files that Git sees as changed.")
        .Command { name, .. } if name == "changed" => {
            let keys: Vec<iv.PickerKey> = [iv.PickerKey { keys: "<C-a>", description: "Stage" }]
            state.picker = editor.open_own_picker("Changed files", .Brought { has_preview: true }, keys)
        }
        // iv asks for the items, so we start Git.
        .PickerUsed { picker, how: .ItemsWanted { list, .. } } if picker == state.picker => {
            state.list = list
            state.listing = editor.start_job(git(["status", "--short", "--no-renames", "--untracked-files=all"]))
        }
        .JobWrote { job, lines } if job == state.listing => {
            let _ = editor.add_items(state.list, lines.map { line => item_of(line) })
        }
        .JobEnded { job, .. } if job == state.listing => editor.finish_items(state.list)
        // Enter opens the file, because that is the choice of our items. Our own key is for us.
        .PickerUsed { picker, how: .Chosen { items, keys: "<C-a>", .. } } if picker == state.picker => {
            for item in items { let _ = editor.start_job(git(["add", "--", item.text.clone()])) }
        }
        _ => {}
    }
}

priv fn git(arguments: Vec<str>) -> iv.Job {
    .Run { program: iv.Program { name: "git", arguments: arguments.clone(), tells_lines: true } }
}

/// Git writes ` M src/main.py`: what has happened to the file, in two letters, and its path. A path with spaces is in quotes.
priv fn item_of(line: str) -> iv.PickerItem {
    let parts = line.trim().splitn(" ", 2)
    let path = parts[parts.len() - 1].trim().replace("\"", "")
    iv.PickerItem { text: path.clone(), detail: parts[0].clone(), choice: .Open { path } }
}
```

| In Lua | In Blood |
|:--|:--|
| `iv.picker.open` | `editor.open_own_picker(title, source, keys, query)`. It answers a number, and all events about the picker have it |
| `items` | The source `.List { items }`, or `.Brought`. Then `.ItemsWanted` asks for them: `editor.add_items(list, items)`, and at the end `editor.finish_items(list)` |
| `search` | The source `.Searched`. `.ItemsWanted` comes for each query, with a new number for the list |
| `choose`, `keys` | `.Chosen`, with the items and the key. What `Enter` does is the `choice` of an item. `.Tell` leaves it to you. `selected` is the item at the cursor, also if others are marked |
| `preview` | The `preview` of an item. With `.Asked`, `.PreviewWanted` comes when somebody selects it, and `editor.show_in_preview` answers. `iv.preview_of_text(text, "diff")` makes a preview with colours |
| `on_lines` | A program with `tells_lines: true`, and the event `.JobWrote` |

Each picker ends with one `.Chosen` or one `.Closed`. Answers that come too late do nothing, so you don't have to check.
With `:pick last`, the same picker can come back. It has the same number, and asks for its items again.

Both examples are in the repository: [commits](../../lua/plugins/commits.lua) and [changed](../../blood/plugins/changed/plugin.blood).

See also: [Finding files and text](picker.md), [Writing a Lua plugin](lua-plugin.md), [Writing a plugin in Blood](blood-plugins.md)
