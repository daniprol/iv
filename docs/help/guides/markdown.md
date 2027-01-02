<!-- search: markdown, preview, readme, render, rendered, presented, reading view, present, md, github, notes, mkd, glow, render-markdown -->
# Reading Markdown

See a Markdown text as people will read it: in the place of the text, or next to it.

| Keys | Command | Shows |
|:--|:--|:--|
| `Space m` | `:present` | The page in the place of the text. Again goes back to the text |
| | `:preview` | The page in a window next to the text. Again closes it |

## In the place of the text

The cursor stays at the same letter when you go there and back.

| Keys | Do |
|:--|:--|
| `i`, `a`, `I`, `A`, `o`, `O` | Start typing there, in the text |
| `Space m`, `q` | Go back to the text |
| `Enter` | Follows a link: to a heading, or to another file. Addresses on the web are copied |
| `Ctrl-O` | Comes back from there |
| `]]`, `[[` | Go to the next and the previous heading |
| `gO` | Shows all headings |
| `gy` | Copies the next example |

You can move, search and copy as in any text. Another Markdown text that you open in this window is presented too.

Commands are for the text: `:w` saves it, `:s` replaces something in it, and `:12` goes to its line 12. The status line also shows the line of the text.

In a wide window, the headings stand at the left, and a click goes there.

## Next to the text

The preview changes while you type, and always shows the place where you are in the text. When you go to another Markdown text, it goes along.
If the window is narrow, the preview opens below the text.

`Ctrl-W l` goes there, or a click. The keys from `Enter` on do the same as above, and `q` closes the preview.

## What iv knows

iv knows the Markdown of GitHub, with tables, lists of tasks and notes such as `> [!TIP]`. Images show their description.

See also: [Images](images.md), [Several windows](windows.md)
