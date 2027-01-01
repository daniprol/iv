# iv in the browser

An experiment from 2027-01-01, with Blood 0.0.30. It is not on `main`, and nobody has reviewed it.

The same iv runs in a web page: Vim keys, windows, the picker, themes, help, Lua settings and the colours of Tree-sitter. `web/build.sh` builds it in
`target/web`. Serve that folder with any web server, such as `python3 -m http.server`.

## What we learned

**Blood compiles to WebAssembly**, and all of iv's own packages compile without changes, luna included. Three things need care:

- **The main loop.** A web page may not wait, and iv waits for keys. Blood can keep a value between two calls from JavaScript (`std.hot`), but not
  one with closures in it, and luna's functions are closures. So we keep the main loop, and pause the module while it waits. Browsers can do that
  since Chrome 137, Firefox 153 and Safari 27 (JSPI). For older ones, Binaryen changes the module, which costs no size and no time that we could measure.
  Without Lua, the editor can be kept, and needs none of this.
- **Threads.** There are none. `web/session.blood` answers the requests of the editor at once, from files in memory.
- **The C code of Tree-sitter** needs a C library: that of WASI. Blood has settings for C on macOS, Linux and Windows, but none for WebAssembly, so
  `build.sh` adds them with two small programs in front of `clang` and `wasm-ld`.

| Measured in Chromium 159, headless, on a cloud machine with 4 cores | |
|:--|--:|
| Download with all 34 grammars: gzip, Brotli | 3.3 MB, 2.3 MB |
| Download with 5 languages: gzip, Brotli | 1.8 MB, 1.3 MB |
| From the loaded module to the first picture, with 5 languages | 80 to 126 ms |
| One key until the new picture is painted: median, worst of 236 | 1.0 ms, 2.3 ms |

Firefox, Safari and phones are not tested.

## What is missing for a demo on the website

- Only the grammars that the demo uses. We measured that in a copy of the repository; the build needs a setting for it.
- The mouse, the other cursors of several, wavy lines, input methods for Chinese and the like, and something for phones, which have no Escape key.
- Browsers keep a few keys, such as Ctrl-W, which closes the tab. The demo needs another key for windows.
- Load it only when somebody clicks, so that the page itself stays light.

## A browser as a client of an iv that runs elsewhere

The editor already talks to everything slow with `iv.Request` and `iv.Reply`. If those travel over a WebSocket to `iv --headless`, then this
same module is the client: keys need no network, and files, search, programs and language servers stay on the server. That is what docs/rfc.md asks
for: buffers and edits travel, and not pictures. Still to solve:

- Neither enum can be written as bytes yet, and `edit.Text` has to go over once and then only its edits.
- Several clients on one session need an order for their edits. One client at a time doesn't.
- The server can run programs, so it may only listen on the computer itself, behind SSH, and has to ask for a secret and check the page's origin.
- Which Lua runs where: keymaps in the browser, `iv.run` on the server.

`ui.web` doesn't help: it draws apps made with `ui.App`, and iv draws its own rows. What we need instead is `drawing.blood` and `page/iv.js`,
about 200 lines.
