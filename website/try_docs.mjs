// Reads in the docs like people do, in Chrome, Firefox and Safari's engine, on a computer and on a phone. It fails when something is broken.
//
//     node website/try_docs.mjs http://127.0.0.1:8000/docs/
//
// tools/help/make_website.py has looked at all links between the pages before.
import { chromium, firefox, webkit } from "playwright"

const address = process.argv[2]
const pages = ["", "start/help.html", "guides/settings.html", "guides/window.html", "reference/commands.html", "reference/options/look.html"]
const problems = []

for (const browserType of [chromium, firefox, webkit]) {
  const browser = await browserType.launch()
  for (const [width, height] of [[1440, 900], [390, 844]]) {
    const name = `${browserType.name()} ${width}`
    const page = await browser.newPage({ viewport: { width, height } })
    page.setDefaultTimeout(15000)
    let path = ""
    const complain = (text) => problems.push(`${name}, page "${path}": ${text}`)
    page.on("pageerror", (error) => complain(error.message))
    page.on("requestfailed", (request) => complain(`no answer for ${request.url()}`))
    // 304 only means that the browser has the file already.
    page.on("response", (response) => response.status() < 400 || complain(`${response.status()} for ${response.url()}`))
    for (path of pages) {
      await page.goto(address + path, { waitUntil: "networkidle" })
      const seen = await page.evaluate(async () => {
        await document.fonts.ready
        return {
          wide: document.documentElement.scrollWidth - innerWidth,
          emptyPictures: [...document.images].filter((image) => !image.naturalWidth).map((image) => image.src),
          fonts: [...document.fonts].filter((font) => font.status === "loaded").length,
          title: document.querySelector("main h1")?.textContent,
        }
      })
      if (!seen.title) complain("it has no title")
      if (seen.wide > 0) complain(`it is ${seen.wide} pixels wider than the screen`)
      if (seen.emptyPictures.length) complain(`empty pictures: ${seen.emptyPictures}`)
      if (seen.fonts < 2) complain(`only ${seen.fonts} fonts`)
    }

    // Somebody from Vim types a word of Vim, and comes to the page about settings.
    await page.keyboard.press("/")
    await page.waitForSelector("#mdbook-searchbar:focus")
    await page.keyboard.type("noremap")
    await page.click('#mdbook-searchresults a[href*="guides/settings.html"]')
    await page.waitForURL(/guides\/settings\.html/)
    await page.click(".menu-title")
    await page.waitForURL(new URL("..", address).href)
    console.log("looked at", name)
    await page.close()
  }
  await browser.close()
}

if (problems.length) {
  console.error("\n" + problems.join("\n"))
  process.exit(1)
}
console.log("The docs work.")
