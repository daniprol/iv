-- Plays each case of `cases.txt` in a Neovim of its own, and writes down what is in the files then. `judge.sh` runs this.

local here = vim.fn.getcwd()

local function write(path, bytes)
  local file = assert(io.open(path, "wb"))
  file:write(bytes)
  file:close()
end

-- What is in a file, or nothing if there is none.
local function read(path)
  local file = io.open(path, "rb")
  if not file then return vim.NIL end
  local bytes = file:read("*a")
  file:close()
  return bytes
end

local function play(case)
  local folder = vim.fn.tempname()
  vim.fn.mkdir(folder, "p")
  if case.file ~= vim.NIL then write(folder .. "/file", case.file) end
  local options = case.set ~= "" and { "-c", "set " .. case.set } or {}
  -- The option comes before the file, as in settings.
  vim.list_extend(options, { "-c", "edit file", "-c", 'exe "norm! ' .. case.keys:gsub("<", "\\<") .. '"', "-c", "qa!" })
  local command = vim.list_extend({ vim.v.progpath, "--headless", "-n", "-u", "NONE", "-i", "NONE" }, options)
  local ended = vim.system(command, { cwd = folder, timeout = 10000 }):wait()
  assert(ended.code == 0, "Neovim failed after: " .. case.keys)
  return { file = read(folder .. "/file"), copy = read(folder .. "/copy") }
end

local file, set, expected = vim.NIL, "", {}
for line in io.lines(here .. "/cases.txt") do
  if line:match("^file:") then
    local text = line:gsub("^file: ?", ""):gsub("\\n", "\n"):gsub("\\r", "\r")
    file = text
    if text == "none" then file = vim.NIL end
  elseif line:match("^set:") then
    set = line:gsub("^set: ?", "")
  elseif line ~= "" and not line:match("^#") then
    local case = { set = set, file = file, keys = line }
    local result = play(case)
    -- Always in this order, so that changes are easy to see in Git.
    table.insert(expected, ('{"set":%s,"file":%s,"keys":%s,"result":%s,"copy":%s}\n'):format(
      vim.json.encode(set), vim.json.encode(file), vim.json.encode(line),
      vim.json.encode(result.file), vim.json.encode(result.copy)))
  end
end
write(here .. "/expected.jsonl", table.concat(expected))
