<!-- search: plugin, extension, native plugin, blood, layer, service, on_key, on_event, event, autocmd, hook, compile, fast plugin, api, rust -->
# Writing a plugin in Blood

A plugin in Blood can do everything that iv does itself, and as fast. Use it for work on every key or on large texts, and Lua for everything else.

You need to build iv yourself for this, as the [README](https://github.com/daniprol/iv#try-it) describes.

## A first plugin

This one types `wow` when you press `!`, and counts how often. It has two files, in a folder `plugins/words` of your copy of iv. The first is `package.blood`:

```blood
/// Types a word for you.
Package { name: "words", caps: [], deps: [Dep { name: "iv" }, Dep { name: "vim" }] }
```

`caps: []` means that the plugin can't touch files, programs or the network, and Blood checks that. The second file is `plugin.blood`:

```blood
namespace words

pub layer Plugin: iv.Plugins needs { iv.Plugins } {
    let uses: std.sync.Mutex<u64> = std.sync.Mutex.new(0u64)

    fn on_key(mut editor: iv.Editor, key: vim.Key) -> bool {
        if key.name != "!" || editor.vim.mode != .Normal { return iv.Plugins.on_key(mut editor, key) }
        editor.insert("wow")
        uses.with { mut count => count += 1 }
        true
    }

    fn on_event(mut editor: iv.Editor, event: iv.Event) -> () {
        match event {
            .Started => editor.add_command("words", "Shows how often words has typed something.")
            .Command { name, .. } if name == "words" => editor.message = "${uses.with { count => count }} times"
            _ => {}
        }
        iv.Plugins.on_event(mut editor, event)
    }
}
```

A plugin is a layer around the next plugin. It does its part, and then calls the same function of `iv.Plugins`, so that the others hear of it too. What it remembers is in a `Mutex`.

Three lines put it into iv:

| File | Add |
|:--|:--|
| `workspace.blood` | `"plugins/words"` in `members` |
| `main_loop/package.blood` | `Dep { name: "words" }` in `deps` |
| `main_loop/plugins.blood` | `words.Plugin,` before `iv.Plugins.Last` |

Then build and start it:

```sh
blood run app.main --release -- notes.txt
```

## What you can use

| You want to | Use |
|:--|:--|
| Hear of something | The cases of `iv.Event`: a file was opened, edited, saved or closed, and more |
| Change a text before it's saved | `.Saving`. What you change when you hear of it is saved too |
| Add a command | `editor.add_command(name, description)`. Running it is an event, `.Command` |
| Suggest a key | `editor.keymaps.set_default(keymap)`. Keymaps of the user win |
| Read a text | `editor.buffers[editor.current()].text` |
| Change a text | `editor.change(buffer, edit)`. Undo and all cursors work by themselves |
| Show a message | `editor.message = "Done."` |
| Say what went wrong | `editor.show_problem("There is no such file.")` |
| Show a box | `editor.show_box(box)`, with colours in `highlights` |
| Show signs next to lines | `editor.set_signs(buffer, name, signs)`. They move along with the text |
| Compare with an older text | `editor.compare(buffer, name, old)`. `.Compared` tells the differences, after every edit |
| Run a program, read a file | `editor.start_job(work)`. The result comes as `.JobEnded` |
| Let somebody choose from a list | `editor.open_own_picker(title, source)`. [Building your own picker](own-picker.md#the-same-in-blood) shows one |
| Know when a file changes | `editor.watch(path)`. It comes as `.FileChanged` |

`name` is the name of your plugin, so that plugins don't get in each other's way.

Nothing in this list waits. iv goes on, and tells you later what came out. That is why iv never stops while you type, whatever a plugin does in the background.

## Read a real one

The [Git signs](git.md) are a plugin of this kind, in `plugins/git_signs`. They use nothing that your plugin can't use. Start with `plugin.blood`. Its tests show how to test a plugin without a screen and without the programs that it runs.

See also: [Git signs](git.md), [Building your own picker](own-picker.md)
