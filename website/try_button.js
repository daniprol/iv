// The button "Try iv here" puts the real iv where its picture is. Before somebody presses it, nothing of iv is loaded.
// The folder `try` comes from tools/build_web.sh, and web/README.md explains it.
const button = document.querySelector("#try")
const themes = document.querySelector("#themes")
const picture = document.querySelector(".glass .iv")
const label = button.textContent
let iv = null

// Phones have no Escape key, and 84 letters would be too small there.
button.hidden = !matchMedia("(hover: hover) and (pointer: fine)").matches

button.addEventListener("click", async () => {
  if (iv) return iv.close()
  button.disabled = true
  const description = picture.getAttribute("aria-label")
  try {
    const { tryIv } = await import("./try/try.js")
    const onProgress = (part) => (button.textContent = `Loading ${Math.round(part * 100)} %`)
    iv = await tryIv(picture, { theme: themes.value, font: '"JetBrains Mono"', onProgress })
    // It isn't a picture now.
    picture.removeAttribute("role")
    picture.removeAttribute("aria-label")
    picture.classList.add("is-running")
    button.disabled = false
    button.textContent = "Close iv"
    await iv.closed
    button.textContent = label
  } catch (problem) {
    console.error(problem)
    button.textContent = iv ? "iv has stopped. Try again" : "That didn't work. Try again"
  }
  iv = null
  button.disabled = false
  picture.classList.remove("is-running")
  picture.setAttribute("role", "img")
  picture.setAttribute("aria-label", description)
  button.focus()
})

themes.addEventListener("change", () => iv?.setTheme(themes.value))
