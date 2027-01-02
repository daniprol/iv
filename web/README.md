# iv in a web page

"Try iv here" on the website: the same iv, compiled to WebAssembly. Vim keys, windows, the picker, themes, help, Lua settings, syntax colours and
the mouse are those of the real one. Files are in memory, and there are no programs, so no language servers and no Git.

```sh
tools/build_web.sh                                          # makes target/web
python3 -m http.server --directory target/web               # a page to try it
python3 tests/web/try_in_browser.py firefox target/web      # or chrome, safari, webkit
```

CI does this for each pull request that changes Blood code, in Chrome, Firefox and Safari.

## Where things are

| File | What it does |
|:--|:--|
| `main.blood` | The main loop, and the two functions of the page that it calls |
| `events.blood` | What can happen in the page: a key, the mouse, another size |
| `session.blood` | The editor with its settings, without anything of the page. The tests use this |
| `files.blood` | Answers the requests of the editor, from files in memory. On a computer, `workers` does that |
| `drawing.blood` | The picture as pieces of text and rectangles, which become JSON |
| `page/try.js` | `tryIv(element, options)`, the only thing that a page needs |
| `page/module.js`, `screen.js`, `keyboard.js`, `mouse.js` | Loading, painting, keys, mouse |
| `page/project.js` | The files that you can edit in the demo, and its settings |

## How a page uses it

```js
const { tryIv } = await import("./try/try.js")
const iv = await tryIv(element, { theme: "nord" })
await iv.closed
```

Nothing is loaded before that call. What was in the element stays there until iv is ready, and comes back after `:q`, or when loading fails.

## What needed care

- **Waiting.** A web page may not wait, and iv's main loop waits for keys. Binaryen's Asyncify changes the module so that it can stop in the middle
  and go on later. `std.hot` keeps a value between two calls from JavaScript, but not one with closures in it, and luna's functions are closures.
- **Threads.** There are none, so a request is answered at once, before the next picture.
- **The C code of Tree-sitter** needs a C library: that of WASI. `tools/build_web.sh` explains how it gets there.
- **Size.** Only the grammars for the files of the demo are in it, see `parser/language.blood`. A new language in `project.js` has to be added there.
- **Keys that belong to the browser**, such as Ctrl-W, which closes the tab. There, Alt-W does the same in iv. On a Mac, Ctrl-W is free.

| Measured in Chromium 159, headless, on a cloud machine with 4 cores | |
|:--|--:|
| Download | 1.9 MB |
| From the loaded module to the first picture | about 0.1 s |
| One key until the new picture is painted: median, worst of 236, in the first version | 1.0 ms, 2.3 ms |

## What is missing

- Phones. They have no Escape key, and 84 columns don't fit, so the website shows a picture there.
- Wavy lines under problems, and screen readers, which see only the last line.

## Later: a browser as the client of an iv that runs elsewhere

The editor talks to everything slow with `iv.Request` and `iv.Reply`. If those travel over a WebSocket to `iv --headless`, this module is the
client: keys need no network, while files, programs and language servers stay on the server. Still to solve:

- Neither enum can be written as bytes yet, and `edit.Text` has to go over once and then only its edits.
- Several clients on one session need an order for their edits. One client at a time doesn't.
- The server can run programs, so it may only listen on the computer itself, behind SSH, and has to ask for a secret and check the page's origin.
- Which Lua runs where: keymaps in the browser, `iv.run` on the server.
