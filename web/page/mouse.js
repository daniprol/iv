// Passes on clicks, selecting with the mouse, and the wheel.

/** Answers a function that stops it. */
export function listenToMouse(screen, keyboard, send) {
  const { canvas } = screen
  /** The cell where the mouse was last, while the button is down. */
  let dragged = null
  /** Two fingers on a touchpad move less than a row at a time. */
  let rest = 0
  const stop = new AbortController()
  const { signal } = stop

  canvas.addEventListener("mousedown", (event) => {
    if (event.button !== 0) return
    // Or else the browser takes the focus away from the field again.
    event.preventDefault()
    keyboard.focus()
    dragged = screen.cellAt(event)
    send({ Press: { ...dragged, clicks: event.detail } })
  }, { signal })

  // The mouse may leave the canvas while somebody selects.
  addEventListener("mousemove", (event) => {
    if (!dragged) return
    const cell = screen.cellAt(event)
    if (cell.column === dragged.column && cell.row === dragged.row) return
    dragged = cell
    send({ Drag: cell })
  }, { signal })
  addEventListener("mouseup", () => (dragged = null), { signal })

  canvas.addEventListener("wheel", (event) => {
    // Somebody who reads the page scrolls over us. Only after a click into iv, the wheel is for iv.
    if (!screen.isFocused || event.ctrlKey) return
    event.preventDefault()
    // Firefox counts in lines for some mice, and others in pixels.
    rest += event.deltaMode === WheelEvent.DOM_DELTA_LINE ? event.deltaY : event.deltaY / screen.cellHeight
    const rows = Math.trunc(rest)
    if (rows === 0) return
    rest -= rows
    send({ Scroll: { ...screen.cellAt(event), rows: Math.abs(rows), is_up: rows < 0 } })
  }, { signal, passive: false })

  return () => stop.abort()
}
