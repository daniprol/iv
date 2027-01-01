<!-- search: daf, dif, vaf, cif, text objects, textobjects, treesitter, select function, delete function, delete argument, parameter -->
# Working with functions and arguments

Delete, change, copy or select a whole function, a class or an argument, with the cursor anywhere in it.

```text
daf     deletes the function
cia     lets you type another argument
yic     copies what is inside the class
vaf     selects the function, and af again the one around it
```

They go after any operator, such as `d`, `c`, `y`, `>` or `gu`, and they work in Visual mode.

| Keys | Is |
|:--|:--|
| `af`, `if` | The function. Comments and attributes right above it belong to it |
| `ac`, `ic` | The class, or another type such as a `struct`. In Markdown, the section |
| `aa`, `ia` | The argument, with its comma or without |
| `ao`, `io` | The loop, or the block with a condition, such as `if` with its `else` |
| `au`, `iu` | The call of a function, and its arguments |
| `a/` | The comment |

With `a`, it is all of it. With `i`, it is what is inside: without the name, the brackets or the comma.

- A count takes the one around it: `d2af` deletes the function that contains this function.
- `.` does the same again at another place.
- With several cursors, each one works on its own function.

This works in the languages with exact colours, and in Blood. See [Colours for code](colours.md).

> [!TIP]
> In a very large file, the first one can take a moment. `Ctrl-C` cancels it. You can go on typing, and nothing is lost.

See also: [Opening and saving files](files.md)
