---
name: iv-code
description: Write, change or review Blood code in iv. Use before touching any .blood file or package.blood in this repository.
---

# Writing Blood for iv

The reader is a Python or JavaScript developer who is learning Blood. `docs/blood-style.md` has the rules and the surprises. Read it once per session.

## Before

1. Find the package that the change belongs in (table in `docs/rfc.md`). If it needs files, programs or the clock, it's a `Request` and a worker.
2. Look for what exists: `blood map --sig 'edit.*'` for our packages, `blood map --sig 'std.text.*'` for the standard library, `blood pkg search WORD` for Blood's own packages.
   Don't trust your memory of Blood. It is young, and much that you remember is Rust.
3. Read the file that you change from top to bottom, and one file next to it.

## While you write

1. Write the test first if you can say what should happen. In `vim`, let Neovim say it.
2. Write the plain version. Run `blood check` often, and fix the first error first: the others may be caused by it.
3. If the compiler refuses something, grep `docs/blood-style.md`, then `blood guide traps`. Don't work around it with `Shared`, `linear` or a copy of everything
   before you understand why.
4. Did something surprise you? Add a line to the table in `docs/blood-style.md`.

## After

1. `tools/check.sh`. It also builds, because `blood check` accepts some code that `blood build` refuses.
2. Try it in the running editor.
3. Touched what happens on each key, on each row, or at the start? Run `tools/bench.sh` before and after, and put both numbers in the pull request.

## Review your own diff

Answer each with yes, or change the code:

- Could a newcomer say what each function does from its name and first line?
- Are the words those from the table in `docs/blood-style.md`?
- Is there anything that only a later feature needs? Take it out.
- Is every `match` on our enums complete, without `_ =>`?
- Can a number from a user, a file, Lua or a server make an index or a subtraction stop the program?
- Does each failure reach somebody who can do something about it?
- Does each new comment say something that the code doesn't?
