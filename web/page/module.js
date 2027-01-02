// Loads iv, which is a WebAssembly module, and talks to it.
//
// iv waits for keys in the middle of its main loop, but a page may never wait. So Asyncify has changed the module: when iv calls `wait`, it leaves
// all of its functions, and remembers in `stack` where it was. `run` calls it again when something has happened, and iv goes on there.
// https://kripken.github.io/blog/wasm/2019/07/16/asyncify.html

/** The states of Asyncify that we care about. */
const RUNNING = 0
const LEAVING = 1

/** In bytes. iv is only two functions deep when it waits, so it needs far less. */
const STACK_SIZE = 65536

export async function startModule(onProgress) {
  const decoder = new TextDecoder()
  const encoder = new TextEncoder()
  /** Events that iv hasn't seen yet, and the function that wakes it. */
  const waiting = []
  let wake = () => {}
  let milliseconds = 0
  let stack = 0
  let iv = null

  const module = {
    onDrawing: () => {},
    /** Tells iv something: a `PageEvent` from web/events.blood. */
    send(event) {
      waiting.push(event)
      wake()
    },
    /** Runs iv until somebody quits. */
    async run() {
      iv.__wasm_call_ctors?.()
      // A page of memory of our own. iv doesn't touch it.
      stack = iv.memory.grow(1) * 65536
      new Uint32Array(iv.memory.buffer, stack, 2).set([stack + 8, stack + STACK_SIZE])
      iv.main(0, 0)
      while (iv.asyncify_get_state() === LEAVING) {
        iv.asyncify_stop_unwind()
        await somethingHappens()
        iv.asyncify_start_rewind(stack)
        iv.main(0, 0)
      }
    },
  }

  async function somethingHappens() {
    if (waiting.length > 0) return
    let timer
    await new Promise((done) => {
      wake = done
      if (milliseconds > 0) timer = setTimeout(() => module.send("Quiet"), milliseconds)
    })
    clearTimeout(timer)
  }

  const page = {
    iv_page_show(start, length) {
      module.onDrawing(JSON.parse(decoder.decode(new Uint8Array(iv.memory.buffer, start >>> 0, length))))
    },
    iv_page_now: () => performance.now(),
    iv_page_wait(start, room, longest) {
      if (iv.asyncify_get_state() === RUNNING) {
        milliseconds = longest
        iv.asyncify_start_unwind(stack)
        return 0
      }
      iv.asyncify_stop_rewind()
      return encoder.encodeInto(JSON.stringify(waiting.shift()), new Uint8Array(iv.memory.buffer, start >>> 0, room)).written
    },
  }
  // The C library of Tree-sitter can print, but never does. 8 means that there is no such file.
  const nothing = { fd_close: () => 8, fd_seek: () => 8, fd_write: () => 8 }
  // These marks show in the developer tools of a browser what takes long. The test prints them when iv doesn't open.
  performance.mark("iv: starts to load")
  const bytes = await load(new URL("iv.wasm.gz", import.meta.url), onProgress)
  performance.mark("iv: is loaded and unpacked")
  iv = (await WebAssembly.instantiate(bytes, { env: page, wasi_snapshot_preview1: nothing })).instance.exports
  performance.mark("iv: is compiled")
  return module
}

/** Loads a file that is packed with gzip, and unpacks it. */
async function load(url, onProgress) {
  const answer = await fetch(url)
  if (!answer.ok) throw new Error(`Can't load ${url}: ${answer.status}`)
  const total = Number(answer.headers.get("content-length"))
  let loaded = 0
  const counter = new TransformStream({
    transform(part, controller) {
      loaded += part.length
      if (total > 0) onProgress(Math.min(loaded / total, 1))
      controller.enqueue(part)
    },
  })
  return new Response(answer.body.pipeThrough(counter).pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()
}
