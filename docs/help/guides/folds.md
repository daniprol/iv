<!-- search: fold, folding, unfold, collapse, expand, hide lines, outline, foldmethod, zf, za, zM, zR -->
# Folding code

Make a function, a list or a comment one line, to see more of the rest.

```text
za      closes the fold at the cursor, or opens it
zM      closes everything, for an overview
zR      opens everything
```

A closed fold shows its first line, and how many lines are hidden:

```text
def area(r: float) -> float: ⋯ 12 lines
```

iv finds out by itself what can be folded, in all languages with [exact colours](colours.md) and in Blood. In Markdown, those are
the sections.

## All keys

| Keys | Does |
|:--|:--|
| `za` | Closes the fold at the cursor, or opens it |
| `zc`, `zo` | Closes it, opens it. `zc` again closes the one around it |
| `zA`, `zC`, `zO` | The same for all folds around the cursor, or inside the closed one |
| `zM`, `zR` | Closes all, opens all |
| `zv` | Opens as many as it takes to see the cursor |

## Working with closed folds

- `j` and `k` go over a fold as if it was one line.
- `dd`, `yy` and other commands for whole lines take all of it.
- Wherever the cursor goes in another way, such as with a search, the fold opens.
- Each window has folds of its own, so you can have the overview next to the code.

See also: [Working with functions and arguments](code-objects.md), [Long lines and scrolling](scrolling.md)
