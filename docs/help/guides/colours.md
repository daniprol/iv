<!-- search: syntax, highlighting, highlight, treesitter, tree-sitter, parser, language, filetype, ft, colorscheme, set ft -->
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
| Exact colours | Bash, C, C++, CSS, diff, Go, HTML, Java, JavaScript, JSON, Lua, Markdown, PHP, Python, Ruby, Rust, TOML, TypeScript, TSX, YAML |
| Simple colours | Blood, Kotlin, SQL, Swift |

With exact colours, iv knows what a word is: the name of a function, a parameter, a type. Simple colours only know words, texts, numbers and
comments.

Languages inside others have their colours too: JavaScript and CSS in HTML, HTML around PHP, and blocks of code in Markdown that say their language:

````markdown
```python
print("hello")
```
````

## Large files

Colours never make you wait. In the first moment after you open a file, they are simple or missing, and the exact ones follow.

- Above 20 MB, a file has simple colours or none, because the exact ones would take too much memory.
- In a window with very long lines, only the first 100 KB have exact colours.

See also: [Opening and saving files](files.md)
