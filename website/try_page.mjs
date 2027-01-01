// Uses the page like people do, in Chrome, Firefox and Safari's engine, on a computer and on a phone. It fails when something is broken.
//
//     node website/try_page.mjs http://127.0.0.1:8000/
import { chromium, firefox, webkit } from "playwright"

const address = process.argv[2]
const problems = []
const links = new Set()

for (const browserType of [chromium, firefox, webkit]) {
  const browser = await browserType.launch()
  for (const [width, height] of [[1440, 900], [390, 844]]) {
    const name = `${browserType.name()} ${width}`
    const complain = (text) => problems.push(`${name}: ${text}`)
    const page = await browser.newPage({ viewport: { width, height } })
    page.on("pageerror", (error) => complain(error.message))
    page.on("requestfailed", (request) => complain(`no answer for ${request.url()}`))
    page.on("response", (response) => response.ok() || complain(`${response.status()} for ${response.url()}`))
    await page.goto(address, { waitUntil: "networkidle" })

    const seen = await page.evaluate(async () => {
      await document.fonts.ready
      return {
        wide: document.documentElement.scrollWidth - innerWidth,
        emptyPictures: [...document.images].filter((image) => !image.naturalWidth).map((image) => image.src),
        fonts: [...document.fonts].filter((font) => font.status === "loaded").length,
        // A picture of iv that is wider than its frame is cut off.
        cutOff: [...document.querySelectorAll(".iv pre")].filter((text) => text.scrollWidth > text.clientWidth + 1).length,
        links: [...document.links].map((link) => link.href),
      }
    })
    if (seen.wide > 0) complain(`the page is ${seen.wide} pixels wider than the screen`)
    if (seen.emptyPictures.length) complain(`empty pictures: ${seen.emptyPictures}`)
    if (seen.fonts < 4) complain(`only ${seen.fonts} of 4 fonts`)
    if (seen.cutOff) complain(`${seen.cutOff} pictures of iv are cut off`)
    seen.links.forEach((link) => links.add(link.split("#")[0]))

    const colour = () => page.$eval(".iv", (iv) => getComputedStyle(iv).backgroundColor)
    const before = await colour()
    await page.selectOption("#themes", "rose-pine-dawn")
    if ((await colour()) === before) complain("the menu doesn't change the theme")

    if (browserType === chromium) {
      await page.context().grantPermissions(["clipboard-read", "clipboard-write"])
      await page.click("#copy")
      const copied = await page.evaluate(() => navigator.clipboard.readText())
      if (copied !== (await page.textContent("#install code"))) complain(`the button copied "${copied}"`)
    }
    console.log("looked at", name)
    await page.close()
  }
  await browser.close()
}

for (const link of links) {
  const answer = await fetch(link).catch((error) => ({ ok: false, status: error.message }))
  console.log(answer.status, link)
  if (!answer.ok) problems.push(`${answer.status} for the link ${link}`)
}

if (problems.length) {
  console.error("\n" + problems.join("\n"))
  process.exit(1)
}
console.log("The page works.")
