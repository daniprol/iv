// Passes on what somebody types.
//
// A field that nobody sees has the focus. With it, the browser helps with everything that is more than one key: accents, Chinese and Japanese,
// and pasting.

const isMac = /Mac|iPhone|iPad/.test(navigator.platform)
const NAMES = { ArrowUp: "Up", ArrowDown: "Down", ArrowLeft: "Left", ArrowRight: "Right" }
/** What iv does with Cmd on a Mac. All others, such as Cmd-R and Cmd-T, belong to the browser. */
const WITH_CMD = ["a", "c", "s", "x", "z"]
/** Loading the page again, the whole screen, and the tools for developers. */
const KEYS_OF_BROWSER = ["F5", "F11", "F12"]

export class Keyboard {
  constructor(screen, send) {
    this.screen = screen
    this.send = send
    this.hasTyped = false
    this.field = document.createElement("textarea")
    this.field.setAttribute("aria-label", "iv, a text editor. Tab and Escape belong to it. To leave it, type colon, q, exclamation mark, Enter.")
    for (const name of ["autocomplete", "autocorrect", "autocapitalize"]) this.field.setAttribute(name, "off")
    this.field.spellcheck = false
    // It is where the cursor is, because there the system shows its list of Chinese words. Small letters would make iPads zoom in.
    this.field.style.cssText =
      "position: absolute; left: 0; top: 0; width: 1px; height: 1em; padding: 0; border: 0; margin: 0; opacity: 0; resize: none; font-size: 16px; pointer-events: none"
    screen.box.append(this.field)
    this.field.addEventListener("keydown", (event) => this.press(event))
    this.field.addEventListener("input", (event) => { if (!event.isComposing) this.takeText() })
    this.field.addEventListener("compositionend", () => this.takeText())
    this.field.addEventListener("paste", (event) => {
      event.preventDefault()
      const text = event.clipboardData.getData("text/plain")
      if (text) send({ Paste: { text } })
    })
    this.field.addEventListener("focus", () => screen.setFocused(true))
    this.field.addEventListener("blur", () => screen.setFocused(false))
    this.askBeforeLeaving = (event) => { if (this.hasTyped && document.activeElement === this.field) event.preventDefault() }
    // In Vim, Ctrl-W is for windows. In most browsers it closes the tab, and a page can only ask whether that was meant.
    if (!isMac) addEventListener("beforeunload", this.askBeforeLeaving)
  }

  focus() { this.field.focus({ preventScroll: true }) }

  stop() { removeEventListener("beforeunload", this.askBeforeLeaving) }

  /** Moves the field to the cursor. */
  follow(drawing) {
    const cursor = drawing.cursors.find((cursor) => cursor.is_main)
    if (!cursor) return
    this.field.style.left = `${cursor.x * this.screen.cellWidth}px`
    this.field.style.top = `${cursor.y * this.screen.cellHeight}px`
  }

  press(event) {
    // A part of a longer word, which comes with `compositionend`, or a key of a phone, which comes with `input`.
    if (event.isComposing || ["Dead", "Process", "Unidentified"].includes(event.key)) return
    if (["Shift", "Control", "Alt", "AltGraph", "Meta", "CapsLock", "Fn"].includes(event.key) || KEYS_OF_BROWSER.includes(event.key)) return
    const isLetter = [...event.key].length === 1
    const letter = event.key.toLowerCase()
    const isPaste = (letter === "v" && (isMac ? event.metaKey : event.ctrlKey && event.shiftKey)) || (event.key === "Insert" && event.shiftKey)
    if (isPaste || (event.metaKey && !(isMac && WITH_CMD.includes(letter)))) return
    event.preventDefault()
    this.hasTyped = true

    // With AltGr, or with Option on a Mac, people type signs such as @ and {.
    const isSign = isLetter && (event.getModifierState("AltGraph") || (isMac && event.altKey))
    const key = {
      name: NAMES[event.key] ?? event.key, ctrl: event.ctrlKey && !isSign, alt: event.altKey && !isSign,
      shift: event.shiftKey, cmd: event.metaKey,
    }
    if (isLetter) {
      // Shift is already in the letter, except with Ctrl or Cmd: then letters are small.
      const isChord = key.ctrl || key.cmd
      if (isChord) key.name = letter
      key.shift &&= isChord
    }
    // Ctrl-W never reaches us where it closes the tab, so Alt-W takes its place.
    if (!isMac && key.alt && key.name === "w") Object.assign(key, { ctrl: true, alt: false })
    this.send({ Key: key })
  }

  takeText() {
    for (const letter of this.field.value) {
      this.send({ Key: { name: letter === "\n" ? "Enter" : letter, ctrl: false, alt: false, shift: false, cmd: false } })
    }
    this.field.value = ""
  }
}
