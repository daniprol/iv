"""The project that the recordings show: a small server for files, with a few branches and a server to push to."""

import os, pathlib, shutil, subprocess, time

SERVER = """import { createServer } from "node:http"
import { readFile } from "node:fs/promises"
import { typeOf } from "./types.js"
import { log } from "./log.js"

export interface Options {
  root: string
  port: number
}

/** Serves the files of a folder. */
export function serve(options: Options) {
  const server = createServer()
  server.on("request", async (req, res) => {
    const path = options.root + req.url
    log(`${req.method} ${path}`)
    try {
      res.setHeader("content-type", typeOf(path))
      res.end(await readFile(path))
    } catch {
      res.writeHead(404).end("not found")
    }
  })
  server.listen(options.port)
  return server
}
"""
FILES = {
    "src/server.ts": SERVER,
    "src/types.ts": """const types: Record<string, string> = {
  html: "text/html",
  css: "text/css",
  svg: "image/svg+xml",
}

/** What the browser should make of a file. */
export function typeOf(path: string) {
  return types[path.split(".").pop() ?? ""] ?? "text/plain"
}
""",
    "src/log.ts": """/** Writes one line, with the time in front. */
export function log(text: string) {
  console.log(new Date().toISOString(), text)
}
""",
    "src/index.ts": """import { existsSync } from "node:fs"
import { serve } from "./server.js"
import { log } from "./log.js"

const port = Number(process.env.PORT ?? 3000)
const root = process.argv[2] ?? "public"

if (!existsSync(root)) {
  log(`There is no folder ${root}.`)
  process.exit(1)
}

const server = serve({ root, port })
log(`Open http://localhost:${port}`)

// Lets the last answers go out before it ends.
process.on("SIGINT", () => {
  log("Closing")
  server.close(() => process.exit(0))
})
""",
    "src/server.test.ts": """import { serve } from "./server.js"

const server = serve({ root: "public", port: 0 })
server.close()
""",
    "public/index.html": "<h1>drip</h1>\n",
    "public/style.css": "body { margin: 0 }\n",
    "README.md": "# drip\n\nA small server for files.\n",
    "package.json": '{\n  "name": "drip",\n  "type": "module"\n}\n',
    "tsconfig.json": '{\n  "compilerOptions": { "strict": true, "types": ["node"], "module": "nodenext", "noEmit": true }\n}\n',
    ".gitignore": "node_modules\n",
}


def make(folder, node_modules):
    """Makes the project in `folder`, and answers its path. `folder` also gets the settings of iv."""
    folder = pathlib.Path(folder)
    shutil.rmtree(folder, ignore_errors=True)
    p = folder / "drip"
    p.mkdir(parents=True)
    (folder / "iv").mkdir()
    (folder / "iv/init.lua").write_text(
        'iv.opt.number = true\niv.opt.expandtab = true\niv.opt.shiftwidth = 2\niv.opt.theme = "blood"\n'
    )
    (folder / ".gitconfig").write_text("[user]\n\tname = Ada\n\temail = ada@example.com\n[init]\n\tdefaultBranch = main\n")
    now = time.time()
    step = [0]

    def git(*a, who="Ada", ago=None):
        e = dict(os.environ, HOME=str(folder), GIT_CONFIG_NOSYSTEM="1")
        if ago is not None:
            d = f"{int(now-ago*3600)} +0000"
            e.update(
                GIT_AUTHOR_DATE=d, GIT_COMMITTER_DATE=d, GIT_AUTHOR_NAME=who, GIT_AUTHOR_EMAIL=who.lower() + "@example.com"
            )
        subprocess.run(["git", *a], cwd=p, env=e, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def write(n, t):
        (p / n).parent.mkdir(parents=True, exist_ok=True)
        (p / n).write_text(t)

    def commit(m, files, **k):
        for n, t in files.items():
            write(n, t)
        git("add", ".")
        git("commit", "-qm", m, **k)

    git("init", "-q")
    plain = (
        SERVER.replace('import { typeOf } from "./types.js"\nimport { log } from "./log.js"\n', "")
        .replace("    log(`${req.method} ${path}`)\n", "")
        .replace('      res.setHeader("content-type", typeOf(path))\n', "")
    )
    commit(
        "Serve a folder",
        {n: (plain if n == "src/server.ts" else t) for n, t in FILES.items() if n not in ("src/types.ts", "src/log.ts")},
        ago=75,
    )
    git("switch", "-qc", "feat/types")
    commit("Know the types of files", {"src/types.ts": FILES["src/types.ts"]}, who="Grace", ago=52)
    typed = plain.replace('"node:fs/promises"\n', '"node:fs/promises"\nimport { typeOf } from "./types.js"\n').replace(
        "    try {\n", '    try {\n      res.setHeader("content-type", typeOf(path))\n'
    )
    commit("Tell the browser the type", {"src/server.ts": typed}, who="Grace", ago=50)
    git("switch", "-q", "main")
    commit("Write a log", {"src/log.ts": FILES["src/log.ts"]}, ago=49)
    git("merge", "-q", "--no-ff", "-m", "Merge feat/types", "feat/types", ago=27)
    git("branch", "-qd", "feat/types")
    commit("Log each request", {"src/server.ts": SERVER}, ago=25)
    git("switch", "-qc", "feat/page")
    commit("Give the page a title", {"public/index.html": "<title>drip</title>\n<h1>drip</h1>\n"}, who="Mia", ago=23)
    commit(
        "Use the letters of the system", {"public/style.css": "body { margin: 0; font-family: system-ui }\n"}, who="Mia", ago=22
    )
    git("switch", "-q", "main")
    commit("Ignore the built files", {".gitignore": "node_modules\ndist\n"}, who="Grace", ago=21)
    git("merge", "-q", "--no-ff", "-m", "Merge feat/page", "feat/page", ago=20)
    git("branch", "-qd", "feat/page")
    commit(
        "Check the types in each test",
        {"package.json": '{\n  "name": "drip",\n  "type": "module",\n  "scripts": { "test": "tsc && node --test" }\n}\n'},
        ago=6,
    )
    subprocess.run(["git", "init", "-q", "--bare", str(folder / "server.git")], check=True)
    git("remote", "add", "origin", str(folder / "server.git"))
    git("push", "-q", "-u", "origin", "main")
    git("switch", "-qc", "fix/paths")
    commit("Explain how to start it", {"README.md": FILES["README.md"] + "\nStart it with `npm start`.\n"}, ago=3)
    os.symlink(node_modules, p / "node_modules")
    return p
