// Draws a recording in xterm.js: node draw.js code. Each picture that differs is a PNG, and list.txt says how long it stays.
const { chromium } = require("playwright"),
  fs = require("fs"),
  path = require("path"),
  { createHash } = require("crypto")
const name = process.argv[2],
  work = path.join(__dirname, "../../target/recordings")
process.chdir(work)
const d = JSON.parse(fs.readFileSync(name + ".json"))
const out = path.join(work, "frames-" + name)
fs.rmSync(out, { recursive: true, force: true })
fs.mkdirSync(out)
const f = (p) => "data:font/ttf;base64," + fs.readFileSync(p).toString("base64")
const css = `@font-face{font-family:JB;src:url(${f("fonts/ttf/JetBrainsMono-Regular.ttf")})}@font-face{font-family:JB;font-weight:700;src:url(${f("fonts/ttf/JetBrainsMono-Bold.ttf")})}@font-face{font-family:JB;font-style:italic;src:url(${f("fonts/ttf/JetBrainsMono-Italic.ttf")})}@font-face{font-family:HG;font-weight:100 900;src:url(${f(path.join(__dirname, "../../website/fonts/hanken-grotesk.woff2"))})}
body{margin:0;background:#14102e;display:inline-block}#t{background:#0f1216;padding:12px 14px 4px}#say{height:54px;display:flex;align-items:center;gap:14px;padding:0 18px;font:500 19px HG;color:#fefaf2;border-bottom:2px solid #43356f}
kbd{font:700 15px JB;background:#fd3040;color:#14102e;padding:4px 10px;white-space:pre}kbd:empty{display:none}.xterm-viewport{overflow:hidden!important}`
;(async () => {
  const b = await chromium.launch()
  const p = await b.newPage({ viewport: { width: 1000, height: 700 }, deviceScaleFactor: 2 })
  await p.setContent(`<body><div id=say><kbd></kbd><span></span></div><div id=t></div>`)
  await p.addStyleTag({ path: "node_modules/@xterm/xterm/css/xterm.css" })
  await p.addStyleTag({ content: css })
  await p.addScriptTag({ path: "node_modules/@xterm/xterm/lib/xterm.js" })
  await p.evaluate(
    async ([rows, cols]) => {
      await Promise.all(["15px JB", "700 15px JB", "italic 15px JB", "19px HG"].map((x) => document.fonts.load(x)))
      window.t = new Terminal({
        rows,
        cols,
        fontSize: 14,
        fontFamily: "JB",
        lineHeight: 1,
        cursorBlink: false,
        theme: { background: "#0f1216", cursor: "#f0525f" },
        allowProposedApi: true,
        minimumContrastRatio: 1,
      })
      t.open(document.getElementById("t"))
      t.focus()
      window.put = (s) =>
        new Promise((r) =>
          t.write(
            Uint8Array.from(atob(s), (c) => c.charCodeAt(0)),
            () => requestAnimationFrame(() => requestAnimationFrame(r)),
          ),
        )
    },
    [d.rows, d.columns],
  )
  await p.waitForTimeout(200)
  const box = await p.locator("body").boundingBox()
  const clip = { x: 0, y: 0, width: Math.ceil(box.width), height: Math.ceil(box.height) }
  // Pieces that come within 40 ms belong together.
  const steps = []
  for (const e of d.events) {
    const l = steps.at(-1)
    const t = Math.max(0, e[0] - d.first)
    if (l && t - l.t < 0.04) l.e.push(e)
    else steps.push({ t, e: [e] })
  }
  let n = 0,
    last = "",
    list = []
  for (let i = 0; i < steps.length; i++) {
    const s = steps[i]
    for (const e of s.e) {
      if (e[1] !== null) await p.evaluate((x) => put(x), e[1])
      else
        await p.evaluate(
          ([k, x]) => {
            document.querySelector("kbd").textContent = k
            document.querySelector("#say span").textContent = x
          },
          [e[2], e[3]],
        )
    }
    const end = i + 1 < steps.length ? steps[i + 1].t : d.last - d.first
    const long = end - s.t
    if (s.t === 0 && i + 1 < steps.length && steps[i + 1].t === 0) continue
    const png = await p.screenshot({ clip })
    const h = createHash("md5").update(png).digest("hex")
    if (h === last) {
      list.at(-1)[1] += long
      continue
    }
    last = h
    const file = String(n++).padStart(4, "0") + ".png"
    fs.writeFileSync(path.join(out, file), png)
    list.push([file, long])
  }
  fs.writeFileSync(
    out + "/list.txt",
    list.map(([f, s]) => `file '${f}'\nduration ${s.toFixed(3)}`).join("\n") + `\nfile '${list.at(-1)[0]}'\n`,
  )
  console.log(name, list.length, "pictures", (d.last - d.first).toFixed(1), "s", clip.width * 2 + "x" + clip.height * 2)
  await b.close()
})()
