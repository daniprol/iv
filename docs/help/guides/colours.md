<!-- search: css, hex, rgb, color picker, colorizer, swatch, syntax, highlighting, highlight, treesitter, tree-sitter, parser, language, filetype, ft, colorscheme, set ft, plugin, colorful -->
# Colours for code

iv colours code by itself, and you don't have to install anything.

It knows the language from the name of the file, or from a first line such as `#!/usr/bin/env python3`. If that is wrong, say which one it is:

```text
:filetype yaml
```

`:filetype` alone shows the language of the file. `:ft` is the same, but shorter.

## Languages

| | |
|:--|:--|
| Exact colours | Bash, C, C++, CMake, CSS, diff, Dockerfile, fish, Go, GraphQL, HTML, INI, Java, JavaScript, JSON, just, Lua, Makefile, Markdown, Nix, PHP, Protocol Buffers, Python, Ruby, Rust, Terraform (HCL), TOML, TypeScript, TSX, XML, YAML, Zig |
| Simple colours | Blood, Kotlin, SQL, Swift |

With exact colours, iv knows what a word is: the name of a function, a parameter, a type. Simple colours only know words, texts, numbers and
comments.

Languages inside others have their colours too: JavaScript and CSS in HTML, HTML around PHP, commands in a Dockerfile, and blocks of code in Markdown that say their language:

````markdown
```python
print("hello")
```
````

## Colours in the text

Where a text names a colour, iv shows what it looks like: the `#` of `#ff8800` stands on a tile in that colour, and so does the `rgb` of `rgb(255 136 0)`. Nothing in the line moves.

- It works in every file, also in settings and notes.
- It knows `#ff8800`, `#ff880080` with its opacity, `rgb()`, `hsl()`, `hwb()`, `oklab()` and `oklch()`.
- Short codes such as `#f80` count in CSS, Sass, Less and HTML. Elsewhere they have to stand in quotation marks, because `#123` can be the number of an issue.
- Names such as `red`, and colours that are made from variables, have no tile.

If you don't want them, write this in your `init.lua`:

```lua
iv.opt.swatches = false
```

## Large files

Colours never make you wait. In the first moment after you open a file, they are simple or missing, and the exact ones follow.

- Above 20 MB, a file has simple colours or none, because the exact ones would take too much memory.
- In a window with very long lines, only the first 100 KB have exact colours.

See also: [Opening and saving files](files.md)
