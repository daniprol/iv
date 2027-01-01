<!-- search: autocomplete, auto-complete, completion, intellisense, suggestions, omnifunc, pum, popup menu, signature help, blink, nvim-cmp, coc, snippets, luasnip, placeholder, tabstop -->
# Completing names

Type the first letters of a name, and choose the rest from a list.

The list opens by itself after the first letter of a name, and after characters such as `.`, if a [language server](language-servers.md) runs for your file. `:servers` says whether one does.

Type a few letters, and press `Tab` for the first row. Or go down with `Ctrl-N`, and press `Enter`.

| Keys | Do |
|:--|:--|
| `Ctrl-N`, `Ctrl-P`, or `Down`, `Up` | Choose the next row, the one before |
| `Ctrl-Y`, `Tab` | Take the chosen row, or the first one |
| `Enter` | Takes the chosen row. If you have chosen none, it starts a new line, as always |
| `Ctrl-E` | Closes the list until the next word |
| `Ctrl-X Ctrl-O`, `Ctrl-Space` | Open the list where there is none |
| `Escape` | Closes it, and goes back to Normal mode |

- **The letters can have others between them:** `rfs` finds `readFileSync`. Upper and lower case are the same.
- **Imports come along.** If a name needs one, iv adds it. `u` takes back both, together with what you typed.
- **Next to the chosen row** stands what the server knows about it, if your window is wide enough.
- **When nothing is left to complete,** `Tab` is a tab. While the list is open, `Ctrl-V Tab` always is one.

## Places to fill in

Some completions come with places for you: a call with its parameters, or a loop with its parts. The first place is selected, and what you type takes its place.

| Keys | Do |
|:--|:--|
| `Tab`, `Shift-Tab` | Go to the next place, the one before |
| `Backspace` | Empties the selected place |
| `Escape` | Ends it, and goes back to Normal mode |

After the last place, `Tab` is a tab again. If the same name stands in several places, you type it in all of them at once. While the list is open, `Tab` takes a row from it. `Ctrl-E` closes the list first.

## Parameters of a call

After a `(`, a box above the line shows the parameters, with the next one in bold. It goes away when the call ends. `Ctrl-S` shows it again.

## Without a language server

`Ctrl-N` completes words that are in your text already, and the closest one is chosen at once. iv looks at the text around the cursor, and not at all of a large file.

## Only when you ask for it

```lua
iv.opt.completion = false
```

Then no list and no parameters come by themselves. `Ctrl-X Ctrl-O`, `Ctrl-Space`, `Ctrl-N` and `Ctrl-S` still work.

See also: [Finding files and text](picker.md), [Your settings](settings.md)
