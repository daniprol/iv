// Puts iv in a web page. This is the only file that a page has to import.
//
//   import { tryIv } from "./try/try.js"
//   const iv = await tryIv(element, { theme: "blood" })
//   iv.setTheme("nord")
//   iv.close()
//   await iv.closed
//
// What is in `element` stays until iv is there, and comes back when somebody types :q, or after `close`.
import { Keyboard } from "./keyboard.js"
import { startModule } from "./module.js"
import { listenToMouse } from "./mouse.js"
import { Screen } from "./screen.js"
import { files, settings, START_FILE } from "./project.js"

/**
 * Loads iv, and answers when somebody can type in it. Fails if that doesn't work, and then nothing in the page has changed.
 *
 * `columns` is how many letters fit in a line. Their size follows from the width of the element. `lineHeight` is a multiple of the size of the
 * letters. `onProgress` hears how much is loaded, from 0 to 1.
 */
export async function tryIv(element, options = {}) {
  const { theme = "blood", columns = 84, lineHeight = 1.32, font = "monospace", onProgress = () => {} } = options
  // The canvas doesn't wait for a font, so we do.
  const [module] = await Promise.all([startModule(onProgress), document.fonts.load(`16px ${font}`), document.fonts.load(`bold 16px ${font}`)])

  const before = [...element.childNodes]
  const screen = new Screen(element, { columns, lineHeight, font })
  const keyboard = new Keyboard(screen, module.send)
  const stopMouse = listenToMouse(screen, keyboard, module.send)
  const watcher = new ResizeObserver(() => {
    if (screen.measure()) module.send({ Resize: { columns: screen.columns, rows: screen.rows } })
  })

  const firstPicture = new Promise((done) => {
    module.onDrawing = (drawing) => {
      if (!screen.box.isConnected) {
        element.replaceChildren(screen.box)
        watcher.observe(element)
        keyboard.focus()
        performance.mark("iv: has drawn its first picture")
        done()
      }
      screen.show(drawing)
      keyboard.follow(drawing)
      if (drawing.copied) navigator.clipboard?.writeText(drawing.copied).catch(() => {}) // The browser may not allow it. Then only iv has the text.
    }
  })
  module.send({ Start: { files, path: START_FILE, settings, theme, columns: screen.columns, rows: screen.rows } })
  const closed = module.run().finally(() => {
    watcher.disconnect()
    stopMouse()
    keyboard.stop()
    if (screen.box.isConnected) element.replaceChildren(...before)
  })
  // If iv ends before its first picture, `closed` says why.
  await Promise.race([firstPicture, closed])
  return { closed, text: () => screen.text(), setTheme: (name) => module.send({ Theme: { name } }), close: () => module.send("End") }
}
