// The project that people find when they try iv: the one from the pictures on the website. Nobody's files are touched.
//
// For each language here, `language_for_web` in parser/language.blood needs its grammar.

export const START_FILE = "src/server.ts"

/** What is in `~/.config/iv/init.lua`. `:settings` opens it, and `:reload` runs it again. */
export const settings = `-- Your settings. Change something here, save it with :w, and type :reload

iv.opt.number = true

-- <Space> and f finds a file.
iv.keymap.set("n", "<Space>f", iv.picker.files, { desc = "Find a file" })

-- <Space> and / finds text in all files.
iv.keymap.set("n", "<Space>/", iv.picker.text, { desc = "Find text" })

-- Runs each time you save.
iv.on("save", function(event)
  print("Saved " .. event.buffer:path() .. ", in the memory of this page")
end)
`

const texts = {
  "src/server.ts": `import { createServer } from "node:http"
import { readFile } from "node:fs/promises"

// What the server needs to know.
interface Options {
  root: string
  port: number
}

/** Serves the files of a folder. */
export function serve(options: Options) {
  const server = createServer()
  server.on("request", async (req, res) => {
    const path = options.root + req.url
    try {
      res.end(await readFile(path))
    } catch {
      res.writeHead(404).end("not found")
    }
  })
  server.listen(options.port)
  return server
}
`,
  "src/index.ts": `import { serve } from "./server"

serve({ root: "public", port: 3000 })
`,
  "src/log.ts": `export function log(text: string) {
  console.log(new Date().toISOString(), text)
}
`,
  "src/server.test.ts": `import { serve } from "./server"

const server = await serve({ root: "public", port: 0 })
server.close()
`,
  "hello.blood": `/// iv is written in Blood, and this is what it looks like.
namespace hello

pub fn greeting(name: str) -> str { "Hello, $name!" }

test "it says the name" {
    assert greeting("iv") == "Hello, iv!"
}
`,
  "README.md": `# drip

A small server for static files. You can change everything here: it is only in
the memory of this page, and gone when you close it.

## Things to try

- \`dd\` deletes a line, \`u\` brings it back, \`ciw\` changes a word.
- \`Ctrl-P\` finds a file by a few letters of its path.
- \`<Space>/\` finds text in all files.
- \`Q\` on several words puts a cursor at each. Then \`ciw\` changes them all.
- \`:vsplit\` shows two files side by side. \`Ctrl-W w\` goes to the other one. If
  your browser keeps \`Ctrl-W\` for itself, take \`Alt-W\`.
- \`:settings\` opens the settings, in Lua. \`:help\` explains everything else.
- \`:q\` leaves iv, as always.

Git signs, language servers and your own files need iv on your computer.
`,
  "package.json": `{
  "name": "drip",
  "type": "module"
}
`,
}

export const files = Object.entries(texts).map(([path, text]) => ({ path, text }))
