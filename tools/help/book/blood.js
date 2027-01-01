// mdBook can colour many languages, but it doesn't know Blood. The colours are in night.css.
hljs.registerLanguage("blood", () => ({
  keywords: {
    keyword: "as break catch const continue defer else enum exports fails fn for fork if impl import in is layer let linear match move mut namespace needs priv provide pub return scope self service struct test trait try type while",
    literal: "true false",
  },
  contains: [
    { className: "comment", begin: "//", end: "$" },
    { className: "string", begin: '"""', end: '"""' },
    { className: "string", begin: '"', end: '"', contains: [{ begin: "\\\\." }] },
    { className: "number", begin: "\\b(0x[0-9A-Fa-f_]+|[0-9][0-9_]*(\\.[0-9]+)?)(u8|u16|u32|u64|i32|i64|f64)?\\b" },
    { className: "meta", begin: "@[a-z_]+" },
    { begin: "\\bfn\\s+", keywords: "fn", end: "(?=[(<])", contains: [{ className: "title", begin: "[A-Za-z_.]+" }] },
    { className: "type", begin: "\\b([A-Z][A-Za-z0-9]*|str|bool|u8|u16|u32|u64|i32|i64|f64)\\b" },
  ],
}))
document.querySelectorAll("code.language-blood").forEach((code) => {
  code.textContent = code.textContent
  hljs.highlightBlock(code)
})
