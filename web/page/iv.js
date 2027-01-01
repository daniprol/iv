// Shows iv on a canvas, and passes on what somebody types.
//
// iv waits for keys in the middle of its main loop. JSPI pauses the module there, so that the page goes on. For browsers without
// JSPI (Chrome before 137, Firefox before 153, Safari before 27) there is iv-old.wasm, which Binaryen's Asyncify has taught the same.
import { files, settings } from "./files.js"

const canvas = document.querySelector("canvas")
const pen = canvas.getContext("2d")
const LETTERS = 15
const LINE = 20
const FONT = "ui-monospace, Menlo, Consolas, 'DejaVu Sans Mono', monospace"
pen.font = `${LETTERS}px ${FONT}`
const COLUMN = pen.measureText("M").width
const columns = Math.floor(Math.min(innerWidth - 40, 1100) / COLUMN)
const rows = Math.floor(Math.min(innerHeight - 110, 640) / LINE)
const scale = devicePixelRatio
canvas.width = columns * COLUMN * scale
canvas.height = rows * LINE * scale
canvas.style.width = `${columns * COLUMN}px`

const colour = (number) => `#${number.toString(16).padStart(6, "0")}`

function paint(drawing) {
  pen.setTransform(scale, 0, 0, scale, 0, 0)
  pen.textBaseline = "middle"
  pen.fillStyle = colour(drawing.background)
  pen.fillRect(0, 0, canvas.width, canvas.height)
  const wide = (text) => [...text].length
  for (const piece of drawing.pieces) {
    pen.fillStyle = colour(piece.behind)
    pen.fillRect(piece.x * COLUMN, piece.y * LINE, wide(piece.text) * COLUMN + 0.5, LINE)
    pen.fillStyle = colour(piece.colour)
    pen.font = `${piece.is_bold ? "bold " : ""}${LETTERS}px ${FONT}`
    pen.fillText(piece.text, piece.x * COLUMN, (piece.y + 0.5) * LINE)
  }
  pen.fillStyle = colour(drawing.cursor)
  pen.globalAlpha = drawing.is_line ? 1 : 0.6
  pen.fillRect(drawing.cursor_x * COLUMN, drawing.cursor_y * LINE, drawing.is_line ? 2 : COLUMN, LINE)
  pen.globalAlpha = 1
  window.drawing = drawing
}

const waiting = [{ kind: "start", name: "/demo/src/server.ts", files: Object.entries(files).flat(), settings, columns, rows }]
let wake = null
function send(event) {
  waiting.push(event)
  wake?.()
}

const NAMES = { ArrowUp: "Up", ArrowDown: "Down", ArrowLeft: "Left", ArrowRight: "Right" }
canvas.addEventListener("keydown", (event) => {
  if (["Shift", "Control", "Alt", "Meta", "Dead"].includes(event.key) || event.metaKey) return
  event.preventDefault()
  const isLetter = event.key.length === 1
  const name = NAMES[event.key] ?? event.key
  send({ kind: "key", name: event.ctrlKey && isLetter ? name.toLowerCase() : name, ctrl: event.ctrlKey, alt: event.altKey, shift: event.shiftKey && (!isLetter || event.ctrlKey) })
})
canvas.addEventListener("paste", (event) => send({ kind: "paste", name: event.clipboardData.getData("text/plain") }))
canvas.focus()

let memory
const decoder = new TextDecoder()
const times = (window.times = { keys: [] })
let began = 0
const hasJspi = "Suspending" in WebAssembly && !location.search.includes("old")

function show(start, length) {
  paint(JSON.parse(decoder.decode(new Uint8Array(memory.buffer, start >>> 0, length))))
  if (began) times.keys.push(performance.now() - began)
  times.first ??= performance.now() - times.ready
}

/** Waits until there is something to tell, if there is nothing yet. */
async function something() {
  if (!waiting.length) await new Promise((done) => (wake = done))
  began = performance.now()
}

function write(start, room) {
  return new TextEncoder().encodeInto(JSON.stringify(waiting.shift()), new Uint8Array(memory.buffer, start >>> 0, room)).written
}

async function load(name, wait) {
  const nothing = { fd_close: () => 8, fd_seek: () => 8, fd_write: () => 8 }
  const imports = { env: { iv_page_show: show, iv_page_wait: wait }, wasi_snapshot_preview1: nothing }
  const { instance } = await WebAssembly.instantiate(await (await fetch(name)).arrayBuffer(), imports)
  memory = instance.exports.memory
  times.ready = performance.now()
  instance.exports.__wasm_call_ctors?.()
  return instance.exports
}

async function run() {
  const iv = await load("iv.wasm", new WebAssembly.Suspending(async (start, room) => {
    await something()
    return write(start, room)
  }))
  await WebAssembly.promising(iv.main)(0, 0)
}

/** Asyncify leaves all functions to wait, and calls them again to go on. What they were doing is kept in `place`. */
async function runOld() {
  const WAITING = 1
  const iv = await load("iv-old.wasm", (start, room) => {
    if (iv.asyncify_get_state() === 0) {
      iv.asyncify_start_unwind(place)
      return 0
    }
    iv.asyncify_stop_rewind()
    return write(start, room)
  })
  const place = memory.grow(1) * 65536
  new Uint32Array(memory.buffer, place, 2).set([place + 8, place + 65536])
  iv.main(0, 0)
  while (iv.asyncify_get_state() === WAITING) {
    iv.asyncify_stop_unwind()
    await something()
    iv.asyncify_start_rewind(place)
    iv.main(0, 0)
  }
}

(hasJspi ? run() : runOld()).catch((problem) => {
  window.problem = String(problem.stack)
  console.error(problem)
})
