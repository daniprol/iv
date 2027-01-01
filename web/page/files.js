// The files of the demo.
export const settings = "iv.opt.number = true\n\n-- Everything in iv can be set in Lua.\niv.keymap.set(\"n\", \"<Space>f\", iv.picker.files, { desc = \"Find a file\" })\niv.on(\"save\", function(event)\n  print(\"Saved \" .. event.buffer:path())\nend)\n"
export const files = {
  "/demo/src/server.ts": "import { createServer } from \"node:http\"\nimport { readFile } from \"node:fs/promises\"\n\n// What the server needs to know.\ninterface Options {\n  root: string\n  port: number\n}\n\n/** Serves the files of a folder. */\nexport function serve(options: Options) {\n  const server = createServer()\n  server.on(\"request\", async (req, res) => {\n    const path = options.root + req.url\n    try {\n      res.end(await readFile(path))\n    } catch {\n      res.writeHead(404).end(\"not found\")\n    }\n  })\n  server.listen(options.port)\n  return server\n}\n",
  "/demo/README.md": "# Try iv\n\nPress `i` to write, `Esc` to stop, and `<C-p>` for *another file*.\n\n```lua\nprint(1 + 2)\n```\n",
  "/demo/init.lua": "iv.opt.number = true\n\n-- Everything in iv can be set in Lua.\niv.keymap.set(\"n\", \"<Space>f\", iv.picker.files, { desc = \"Find a file\" })\niv.on(\"save\", function(event)\n  print(\"Saved \" .. event.buffer:path())\nend)\n",
  "/demo/src/hello.blood": "/// Greets somebody, in the language that iv is written in.\nnamespace hello\n\npub fn greeting(name: str) -> str { \"Hello, $name!\" }\n\ntest \"it says the name\" {\n    assert greeting(\"iv\") == \"Hello, iv!\"\n}\n"
}
