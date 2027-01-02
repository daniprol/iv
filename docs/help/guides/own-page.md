<!-- search: page, buffer, dashboard, sidebar, panel, list, sections, folds, telescope, neogit, menu, popup, which-key, buttons, hints, plugin api, ui, nui, show_own_page, PageLine, KeyMenu -->
# Building your own page

Some things are more than a list to pick from: what Git says about your files, the results of tests, a database. For those, a [plugin in Blood](blood-plugins.md) can have a page of its own, with sections that fold and a key for each thing that one can do there. The status of Git is such a page.

You say which lines there are and which keys work on them. iv does the rest, the same way on every page:

- All motions of Vim work, and so does `/`.
- `Tab`, `l` and `h` fold and unfold. `q` closes the page. `?` shows all keys.
- The mouse works: a click does what `Enter` does, and the right button opens a menu with your keys.
- The line at the bottom says the most important keys, and can be clicked.

Plugins in Lua can't do this yet.

## An example

This plugin lists all lines with `TODO` in the files that are open. `:todos` shows them over the whole window, and `:todos side` at the left edge, next to the tree of files. `Enter` goes to a line:

```blood
namespace todos

pub layer Plugin: iv.Plugins needs { iv.Plugins } {
    fn on_key(mut editor: iv.Editor, key: vim.Key) -> bool { iv.Plugins.on_key(mut editor, key) }

    fn on_event(mut editor: iv.Editor, event: iv.Event) -> () {
        match event {
            .Started => {
                editor.add_command("todos", "Shows the lines with TODO in all open files.")
                editor.add_side_tab(iv.SideTab { name: "todos", title: "To do", command: "todos side" })
            }
            .Command { name: "todos", arguments } => editor.show_own_page(todo_page(editor), if arguments.text == "side" { .Left } else { .Whole })
            // Nothing happens if the page is closed.
            .Edited { .. } | .Opened { .. } => if editor.own_page_place("todos") is .Some(_) { editor.update_own_page(todo_page(editor)) }
            .PageUsed { page: "todos", how: .Pressed { keys: "<CR>", lines } } => if !lines.is_empty() { open(mut editor, lines[0]) }
            _ => {}
        }
        iv.Plugins.on_event(mut editor, event)
    }
}

/// A section for each file, and its lines below it.
priv fn todo_page(editor: iv.Editor) -> iv.OwnPage {
    let lines: Vec<iv.PageLine> = []
    for buffer in editor.open_files() {
        let path = editor.path_of(buffer) ?? continue
        let index = editor.index_of(buffer) ?? continue
        let found: Vec<iv.PageLine> = []
        let text = editor.buffers[index].text
        for i in 0..text.line_count() {
            let line = text.line(i)
            if !line.contains("TODO") { continue }
            let number = "${i + 1}"
            found.push(iv.PageLine { id: "$number:$path", depth: 1, parts: [iv.PagePart { text: line.trim() }], right: [iv.PagePart { text: number, tone: .Quiet }] })
        }
        if found.is_empty() { continue }
        lines.push(iv.PageLine { id: path.clone(), parts: [iv.PagePart { text: path, tone: .Heading }], fold: .Open })
        lines.append_move(found)
    }
    if lines.is_empty() { lines.push(iv.PageLine { id: "nothing", parts: [iv.PagePart { text: "Nothing left to do.", tone: .Quiet }] }) }
    iv.OwnPage { name: "todos", title: "To do", lines, keys: [iv.PageKey { keys: "<CR>", description: "goes to this line", hint: "go there" }] }
}

/// Goes to the line that has this `id`.
priv fn open(mut editor: iv.Editor, id: str) {
    let parts = id.splitn(":", 2)
    if parts.len() < 2 { return }
    if (try std.num.parse_u64(parts[0])).ok() is .Some(line) { editor.open_at(parts[1], line, 0) }
}
```

Each line has an `id`. When you give the page new lines, the cursor stays on the line with the same `id`, wherever that is now, and what was folded stays folded.

## Lines

| In `iv.PageLine` | What it is |
|:--|:--|
| `id` | What the line is about, such as `staged:src/main.py`. Without one, the line separates sections, and the cursor goes over it |
| `depth` | A deeper line belongs to the one above it, and folds with it |
| `parts` | The text. Each part has a `tone`, which is a colour of the [theme](themes.md) |
| `right` | Stands at the right edge, such as a number. It goes away when there is no room |
| `fold` | `.Open` or `.Closed` for lines that fold. You hear `.Unfolded` when somebody opens one, so you can find out then what belongs there |
| `about` | Words for the last line of the screen, while the cursor is there |

## Keys

A key of a page is an `iv.PageKey`. With a `command`, it runs that command, so people can type it with `:` too. Without one, you hear `.Pressed` with the key and the lines.

In a command, `editor.chosen_on_page(name, arguments.lines)` says which lines it is for: that of the cursor, or all that are selected. Call `editor.end_selection()` after that.

Keys with a `hint` are in the line at the bottom. Five or six are enough, because `?` shows all of them.

**If a key starts a program,** call `editor.hold_page(name)`, and `editor.release_page(name)` when the page shows the result. The keys that somebody types meanwhile wait for it, and then work on the right line.

## Menus

One key can lead to several others. This opens a box where `c` commits, `a` changes the last commit, and `-n` is a switch for both:

```blood
editor.open_key_menu(iv.KeyMenu {
    title: "Commit"
    items: [
        iv.KeyMenuItem { keys: "c", command: "gitcommit", description: "what is staged" }
        iv.KeyMenuItem { keys: "a", command: "gitcommit amend", description: "into the last commit" }
    ]
    switches: [iv.KeyMenuSwitch { keys: "-n", argument: "--no-verify", description: "without hooks" }]
})
```

The box opens after a short pause, so nobody has to wait for it who knows the keys. After `-n`, `c` runs `gitcommit --no-verify`. A menu works everywhere, and not only on a page.

**A menu can be a question.** `words` stand above the keys, one line each. With `opens_at_once: true`, the box doesn't wait, because nobody has pressed a key for it. An item with an empty `command` only closes it:

```blood
editor.open_key_menu(iv.KeyMenu {
    title: "Delete the table", words: ["Nobody can undo this.", ""], opens_at_once: true
    items: [
        iv.KeyMenuItem { keys: "y", command: "tabledrop", description: "delete it" }
        iv.KeyMenuItem { keys: "n", command: "", description: "leave it as it is" }
    ]
})
```

**If something has to be found out first,** open the menu at once, and call `editor.update_key_menu` with better words when you know them. It changes only a menu with the same title that is still open.

## Good pages

- **Show the page first,** and find out slow things after that. iv never waits for you.
- **Say what is missing.** A page without lines looks broken. Write "Nothing left to do." instead.
- **Use the same letters as others.** `s` stages, `x` throws away, `Enter` opens.
- **Say with words what a colour says.** Not everybody sees colours, and screen readers read `about`.

The example is in the repository: [todos](../../blood/plugins/todos/plugin.blood).

See also: [Writing a plugin in Blood](blood-plugins.md), [Building your own picker](own-picker.md)
