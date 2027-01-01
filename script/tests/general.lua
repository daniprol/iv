-- Options, commands, keymaps, files and programs. What needs a key or a second script is in script_tests.blood.

test("iv.opt reads and sets options", function()
  iv.opt.tabstop = 3
  equal(iv.opt.tabstop, 3)
  iv.opt.tabstop = 8
  fails("There is no option tabstpo", function() iv.opt.tabstpo = 3 end)
  fails("There is no option tabstpo", function() return iv.opt.tabstpo end)
end)

test("iv.command refuses names that you can't type", function()
  iv.command("Fine", function() end, { desc = "Does nothing." })
  iv.command("Fine", function() end)
  fails("only letters", function() iv.command("not fine", function() end) end)
  fails("function expected", function() iv.command("Broken", "write") end)
end)

test("keymaps can be set and removed", function()
  iv.keymap.set_leader(",")
  iv.keymap.set({ "n", "v" }, "<leader>x", function() end)
  iv.keymap.remove("n", ",x")
  fails("there is no keymap", function() iv.keymap.remove("n", ",x") end)
  iv.keymap.remove("v", "<leader>x")
end)

test("iv.fs writes and reads files", function()
  equal(iv.fs.write("~/new.txt", "hello"), true)
  equal(iv.fs.read("/home/ada/new.txt"), "hello")
  local text, problem = iv.fs.read("/missing")
  equal(text, nil)
  equal(problem, "Can't read /missing: no such file.")
end)

test("iv.run answers what a program wrote", function()
  local result = iv.run({ "echo", "a", "b" }, { input = "in", time_limit = 50 })
  equal(result.code, 3)
  equal(result.output, "echo a b<in>")
  equal(result.error_output, "oh")
  fails("on_lines", function() iv.run({ "echo" }, { on_lines = 3 }) end)
end)

test("waiting works inside pcall", function()
  equal(select(2, pcall(iv.fs.read, "/home/ada/new.txt")), "hello")
end)

test("iv.on refuses events that don't exist", function()
  iv.on({ "open", "edit" }, function() end)
  fails("there is no event", function() iv.on("opne", function() end) end)
end)

test("iv.cmd runs a command, and iv.key waits only when it is called", function()
  show("")
  iv.cmd("split")
  iv.cmd("only")
  equal(#iv.api.windows(), 1)
  equal(type(iv.key), "function")
end)

test("iv.notify shows a message, and takes a function for a click", function()
  iv.notify("The build is done.")
  iv.notify("The build is done.", { title = "make", on_click = function() end })
  fails("function expected", function() iv.notify("Done.", { on_click = "write" }) end)
end)

test("iv.picker opens the lists of iv", function()
  iv.picker.files()
  iv.picker.files("docs")
  iv.picker.text("docs")
  iv.picker.buffers()
  iv.picker.commands()
end)

test("iv.picker.open and iv.picker.choose say what is wrong", function()
  fails("needs items or search, and not both", function() iv.picker.open({ title = "Nothing" }) end)
  fails("needs items or search, and not both", function() iv.picker.open({ items = {}, search = function() end }) end)
  fails("general.lua:", function() iv.picker.open({ title = "Nothing" }) end)
  for _, key in ipairs({ "x", "<CR>", "<Tab>", "<C-q>", "<c-c>", "<C-x>y" }) do
    fails("can't have the key " .. key, function() iv.picker.open({ items = {}, keys = { [key] = function() end } }) end)
  end
  fails("general.lua:", function() iv.picker.open({ items = {}, keys = { x = function() end } }) end)
  fails("iv.picker.choose", function() table.sort({ 2, 1 }, function() iv.picker.choose("Colours", { "red" }) end) end)
end)

test("iv.theme.add makes a theme out of another one", function()
  iv.theme.add("mine", { from = "gruvbox-dark", keyword = "#ff8800" })
  iv.opt.theme = "mine"
  equal(iv.opt.theme, "mine")
  iv.opt.theme = "default"
  fails("needs one to start with", function() iv.theme.add("other", { keyword = "#ff8800" }) end)
  fails("There is no theme nrod", function() iv.theme.add("other", { from = "nrod" }) end)
  fails("no colour keywrod", function() iv.theme.add("other", { from = "nord", keywrod = "#ff8800" }) end)
  fails('keyword can\'t be "red"', function() iv.theme.add("other", { from = "nord", keyword = "red" }) end)
  fails("The option theme has to be", function() iv.opt.theme = "other" end)
end)

test("iv.lsp sets up language servers", function()
  iv.lsp.config("gopls", { cmd = { "gopls", "-v" }, settings = { gopls = { staticcheck = true, buildFlags = { "-tags", "a" } } } })
  iv.lsp.config("mine", { cmd = { "mine" }, filetypes = { "text" } })
  iv.lsp.enable("mine", false)
  fails("so it needs cmd", function() iv.lsp.config("other", { filetypes = { "text" } }) end)
  fails("there is no 'comand' for a server", function() iv.lsp.config("mine", { comand = { "mine" } }) end)
  fails("there is no language server nobody", function() iv.lsp.enable("nobody") end)
  fails("settings can only have texts", function() iv.lsp.config("gopls", { settings = { run = print } }) end)
end)
