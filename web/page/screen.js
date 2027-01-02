// Paints what iv draws on a canvas: a grid of cells, as in a terminal.

/** Letters in such a font are 0.6 times as wide as they are large, or close to it. `measure` finds out. */
const GUESSED_WIDTH = 0.6

/** Lines of frames go from the middle of a cell to these sides: left, right, up, down. Fonts leave gaps between them. */
const FRAMES = {
  "─": [1, 1, 0, 0], "│": [0, 0, 1, 1], "╭": [0, 1, 0, 1], "╮": [1, 0, 0, 1], "╰": [0, 1, 1, 0], "╯": [1, 0, 1, 0],
  "├": [0, 1, 1, 1], "┤": [1, 0, 1, 1], "┬": [1, 1, 0, 1], "┴": [1, 1, 1, 0],
}

const css = (colour) => `#${colour.toString(16).padStart(6, "0")}`
const graphemes = new Intl.Segmenter()

export class Screen {
  constructor(element, { columns, lineHeight, font }) {
    this.element = element
    this.columns = columns
    this.lineHeight = lineHeight
    this.font = font
    this.drawing = null
    this.isFocused = true
    this.box = document.createElement("div")
    this.box.style.cssText = "position: relative; width: 100%; height: 100%; overflow: hidden"
    this.canvas = document.createElement("canvas")
    this.canvas.style.cssText = "display: block; cursor: text"
    this.canvas.setAttribute("aria-hidden", "true")
    this.box.append(this.canvas)
    this.pen = this.canvas.getContext("2d")
    this.measure()
  }

  /** Finds out how large letters are, and how many rows fit. Answers whether the number of rows is a new one. */
  measure() {
    const style = getComputedStyle(this.element)
    const width = this.element.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight)
    const height = this.element.clientHeight - parseFloat(style.paddingTop) - parseFloat(style.paddingBottom)
    this.pen.font = `100px ${this.font}`
    const relativeWidth = this.pen.measureText("M").width / 100 || GUESSED_WIDTH
    this.cellWidth = width / this.columns
    this.letterSize = this.cellWidth / relativeWidth
    this.cellHeight = this.letterSize * this.lineHeight
    const rows = Math.max(Math.floor(height / this.cellHeight + 0.01), 3)
    const hasNewRows = rows !== this.rows
    this.rows = rows
    this.scale = devicePixelRatio
    this.canvas.width = Math.round(width * this.scale)
    this.canvas.height = Math.round(rows * this.cellHeight * this.scale)
    this.canvas.style.width = `${width}px`
    this.canvas.style.height = `${rows * this.cellHeight}px`
    this.paint()
    return hasNewRows
  }

  show(drawing) {
    this.drawing = drawing
    this.paint()
  }

  setFocused(isFocused) {
    this.isFocused = isFocused
    this.paint()
  }

  /** The cell under the mouse. Outside of the screen, the nearest one. */
  cellAt(event) {
    const place = this.canvas.getBoundingClientRect()
    // A page may show us smaller or larger than we are.
    const x = ((event.clientX - place.left) / place.width) * this.columns
    const y = ((event.clientY - place.top) / place.height) * this.rows
    const nearest = (value, count) => Math.min(Math.max(Math.floor(value), 0), count - 1)
    return { column: nearest(x, this.columns), row: nearest(y, this.rows) }
  }

  /** What is on the screen, one line for each row. Canvases can't be read, so the tests need this. */
  text() {
    const cells = Array.from({ length: this.rows }, () => Array(this.columns).fill(" "))
    for (const { x, y, width, text } of this.drawing?.pieces ?? []) {
      const letters = [...text]
      // A letter that takes two cells leaves the second one empty.
      for (let i = 0; i < width; i++) cells[y][x + i] = letters[i] ?? ""
    }
    return cells.map((row) => row.join("").trimEnd()).join("\n")
  }

  // ---- Painting, in pixels of the screen, so that nothing is blurred ----

  left(column) { return Math.round((column * this.canvas.width) / this.columns) }
  top(row) { return Math.round((row * this.canvas.height) / this.rows) }

  paint() {
    if (!this.drawing) return
    const { pen, drawing } = this
    pen.textBaseline = "alphabetic"
    pen.fillStyle = css(drawing.background)
    pen.fillRect(0, 0, this.canvas.width, this.canvas.height)
    for (const piece of drawing.pieces) this.paintPiece(piece, piece.colour, piece.behind)
    for (const cursor of drawing.cursors) this.paintCursor(cursor)
  }

  paintPiece(piece, colour, behind) {
    const { pen } = this
    const top = this.top(piece.y)
    pen.fillStyle = css(behind)
    pen.fillRect(this.left(piece.x), top, this.left(piece.x + piece.width) - this.left(piece.x), this.top(piece.y + 1) - top)
    if (piece.text.trim() === "") return
    pen.fillStyle = pen.strokeStyle = css(colour)
    pen.font = `${piece.is_italic ? "italic " : ""}${piece.is_bold ? "bold " : ""}${this.letterSize * this.scale}px ${this.font}`
    this.baseline = top + Math.round((this.lineHeight / 2 + 0.34) * this.letterSize * this.scale)
    if (/^[\x20-\x7e]*$/.test(piece.text)) {
      pen.fillText(piece.text, this.left(piece.x), this.baseline)
      return
    }
    // Other letters may come from another font, with another width. So each of them gets its own cells.
    const letters = [...graphemes.segment(piece.text)].map((part) => part.segment)
    // iv has counted the cells. If there are more of them than letters, those that aren't Latin take two.
    const hasWide = piece.width > letters.length
    let column = piece.x
    for (const letter of letters) {
      const width = hasWide && letter.codePointAt(0) >= 0x1100 ? 2 : 1
      if (letter in FRAMES) this.paintFrame(FRAMES[letter], column, piece.y)
      else if (letter === "▐") pen.fillRect((this.left(column) + this.left(column + 1)) / 2, top, this.cellWidth * this.scale / 2, this.top(piece.y + 1) - top)
      else pen.fillText(letter, this.left(column), this.baseline, width * this.cellWidth * this.scale)
      column += width
    }
  }

  paintFrame([toLeft, toRight, up, down], column, row) {
    const thickness = Math.max(Math.round(this.scale), 1)
    const [left, right, top, bottom] = [this.left(column), this.left(column + 1), this.top(row), this.top(row + 1)]
    const x = Math.round((left + right - thickness) / 2)
    const y = Math.round((top + bottom - thickness) / 2)
    const { pen } = this
    if (toLeft) pen.fillRect(left, y, x + thickness - left, thickness)
    if (toRight) pen.fillRect(x, y, right - x, thickness)
    if (up) pen.fillRect(x, top, thickness, y + thickness - top)
    if (down) pen.fillRect(x, y, thickness, bottom - y)
  }

  paintCursor(cursor) {
    const { pen, drawing } = this
    const [left, right, top, bottom] = [this.left(cursor.x), this.left(cursor.x + cursor.width), this.top(cursor.y), this.top(cursor.y + 1)]
    const thickness = Math.max(Math.round(1.5 * this.scale), 1)
    pen.fillStyle = pen.strokeStyle = css(drawing.cursor_colour)
    if (!this.isFocused) {
      // As in a terminal: only a frame, when keys go somewhere else.
      pen.lineWidth = thickness
      pen.strokeRect(left + thickness / 2, top + thickness / 2, right - left - thickness, bottom - top - thickness)
      return
    }
    const shape = cursor.is_main ? drawing.cursor_shape : "block"
    if (shape === "line") return pen.fillRect(left, top, thickness, bottom - top)
    if (shape === "underline") return pen.fillRect(left, bottom - 2 * thickness, right - left, 2 * thickness)
    // The letter under a block changes places with its background.
    pen.save()
    pen.beginPath()
    pen.rect(left, top, right - left, bottom - top)
    pen.clip()
    pen.fillRect(left, top, right - left, bottom - top)
    const under = drawing.pieces.findLast((piece) => piece.y === cursor.y && piece.x <= cursor.x && cursor.x < piece.x + piece.width)
    if (under) this.paintPiece(under, drawing.background, drawing.cursor_colour)
    pen.restore()
  }
}
