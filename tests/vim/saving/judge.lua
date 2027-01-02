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

-- Text in a case, with its line ends.
local function text_of(written) return (written:gsub("\\n", "\n"):gsub("\\r", "\r")) end

-- What one Neovim does between opening the file and closing it. The keys go in one by one: of those that come together,
-- Neovim makes one step of undo.
local function play_session(folder, set, keys)
  local command = { vim.v.progpath, "--embed", "--headless", "-n", "-u", "NONE", "-i", "NONE" }
  vim.list_extend(command, { "-c", "set undodir=" .. folder .. "/undo" })
  if set ~= "" then vim.list_extend(command, { "-c", "set " .. set }) end
  -- The option comes before the file, as in settings.
  vim.list_extend(command, { "-c", "edit file" })
  local nvim = vim.fn.jobstart(command, { rpc = true, cwd = folder })
  for key in keys:gsub("<%w+%-?%w*>", "\0%0\0"):gsub("%z%z", "\0"):gmatch("%Z+") do
    for _, one in ipairs(key:match("^<") and { key } or vim.split(key, "")) do
      -- This fails after the last key, because Neovim has ended.
      if pcall(vim.rpcrequest, nvim, "nvim_input", one) then pcall(vim.rpcrequest, nvim, "nvim_get_mode") end
    end
  end
  assert(vim.fn.jobwait({ nvim }, 10000)[1] == 0, "Neovim failed after: " .. keys)
end

local function play(case)
  local folder = vim.fn.tempname()
  vim.fn.mkdir(folder, "p")
  if case.file ~= vim.NIL then write(folder .. "/file", case.file) end
  for _, part in ipairs(vim.split(case.keys, " || ", { plain = true })) do
    local other_text = part:match("^other program: ?(.*)")
    if other_text then write(folder .. "/file", text_of(other_text)) else play_session(folder, case.set, part) end
  end
  return { file = read(folder .. "/file"), copy = read(folder .. "/copy") }
end

local file, set, expected = vim.NIL, "", {}
for line in io.lines(here .. "/cases.txt") do
  if line:match("^file:") then
    local text = text_of(line:gsub("^file: ?", ""))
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
