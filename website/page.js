// The page works without this file. It only adds the button that copies the line, and the menu with the themes.
const copy = document.querySelector("#copy")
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
