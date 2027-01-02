// The page works without this file. It only adds the button that copies the line, the right line for Windows, and the menu with the themes.
const copy = document.querySelector("#copy")
if (navigator.userAgent.includes("Windows")) {
  // The line for Windows goes to the button, and the other one below.
  const [first, second] = document.querySelectorAll("#install code, #windows code")
  ;[first.textContent, second.textContent] = [second.textContent, first.textContent]
  document.querySelector("#windows").firstChild.textContent = "On macOS and Linux: "
}
if (navigator.clipboard) {
  copy.hidden = false
  copy.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(document.querySelector("#install code").textContent)
      copy.textContent = "Copied"
    } catch {
      copy.textContent = "Select it"
    }
    setTimeout(() => (copy.textContent = "Copy"), 1600)
  })
}

const themes = document.querySelector("#themes")
const showTheme = () => (document.documentElement.dataset.theme = themes.value)
themes.parentElement.hidden = false
themes.addEventListener("change", showTheme)
// Firefox remembers what was chosen before a reload.
showTheme()
