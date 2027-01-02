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
      // Pictures far below wait until somebody comes near.
      for (const image of document.images) image.loading = "eager"
      await Promise.allSettled([...document.images].map((image) => image.decode()))
      return {
        wide: document.documentElement.scrollWidth - innerWidth,
        emptyPictures: [...document.images].filter((image) => !image.naturalWidth).map((image) => image.src),
        fonts: [...document.fonts].filter((font) => font.status === "loaded").length,
        links: [...document.links].map((link) => link.href),
      }
    })
    if (seen.wide > 0) complain(`the page is ${seen.wide} pixels wider than the screen`)
    if (seen.emptyPictures.length) complain(`empty pictures: ${seen.emptyPictures}`)
    if (seen.fonts < 4) complain(`only ${seen.fonts} of 4 fonts`)
    seen.links.forEach((link) => links.add(link.split("#")[0]))

    // Each choice shows one picture of iv, and one that is wider than its frame is cut off.
    for (const [name, frame] of [["code", ".glass"], ["git", ".screen"]]) {
      for (const choice of await page.$$(`[name="${name}"]`)) {
        await choice.evaluate((button) => button.click())
        const pictures = await page.$$eval(`${frame} pre`, (all) => all.filter((text) => text.checkVisibility()).map((text) => text.scrollWidth - text.clientWidth))
        const value = await choice.getAttribute("value")
        if (pictures.length !== 1) complain(`"${value}" shows ${pictures.length} pictures of iv`)
        if (pictures.some((more) => more > 1)) complain(`the picture "${value}" is cut off`)
      }
    }
    if (await page.$$eval(".lua-code", (all) => all.some((text) => text.scrollWidth > text.clientWidth + 1))) complain("the Lua code is cut off")

    const colour = () => page.$eval(".iv", (iv) => getComputedStyle(iv).backgroundColor)
    const before = await colour()
    await page.selectOption("#themes", "rose-pine-dawn")
    if ((await colour()) === before) complain("the menu doesn't change the theme")

    if (browserType === chromium) {
      await page.context().grantPermissions(["clipboard-read", "clipboard-write"])
      for (const [system, end] of [["windows", "| iex"], ["unix", "| sh"]]) {
        await page.$eval(`#install [value="${system}"]`, (button) => button.click())
        await page.click("#copy")
        const copied = await page.evaluate(() => navigator.clipboard.readText())
        if (!copied.endsWith(end)) complain(`the button copied "${copied}" for ${system}`)
      }
    }
    // What the button brings is tried in tests/web/try_in_browser.py. This is only about its place in the page.
    const button = page.locator("#try")
    if (width < 641) {
      if (await button.isVisible()) complain("phones have the button that starts iv")
    } else if (!(await button.isVisible())) {
      complain("there is no button that starts iv")
    } else {
      const size = () => page.$eval(".glass .iv", (iv) => [iv.clientWidth, Math.round(iv.clientHeight / 4)].join(" x "))
      const pictureSize = await size()
      await button.click()
      await page.waitForSelector(".glass canvas", { timeout: 30000 })
      if ((await size()) !== pictureSize) complain(`iv has another size than its picture: ${await size()}, not ${pictureSize}`)
      await page.keyboard.type(":q")
      await page.keyboard.press("Enter")
      await page.waitForFunction(() => !document.querySelector(".glass canvas"), null, { timeout: 5000 })
    }
    console.log("looked at", name)
    await page.close()
  }
  await browser.close()
}

for (const link of links) {
  const answer = await fetch(link).catch((error) => ({ ok: false, status: error.message }))
  // Node stops with an error of its own when a server hangs up while a large page waits to be read.
  await answer.arrayBuffer?.()
  console.log(answer.status, link)
  if (!answer.ok) problems.push(`${answer.status} for the link ${link}`)
}

if (problems.length) {
  console.error("\n" + problems.join("\n"))
  process.exit(1)
}
console.log("The page works.")
