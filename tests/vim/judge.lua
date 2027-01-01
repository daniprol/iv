-- Plays keys in real Neovim, and writes down what it did. `judge.sh` runs this for each file in `cases`.
--
--     nvim --headless -u NONE -l judge.lua cases/words.txt expected/words.jsonl
--
-- Every case gets a Neovim of its own, so that no case can see what an earlier one left behind.

local cases_path, expected_path = _G.arg[1], _G.arg[2]
local REGISTERS = '"-.0123456789abcdefghijklmnopqrstuvwxyz'

-- Runs in the Neovim of the case, when all keys are pressed.
local describe = [[
  -- The register `.` also has keys such as Backspace, as byte 128 and two more. We want the text that they led to.
  local function typed_text(text)
    local typed, at = "", 1
    while at <= #text do
      if text:byte(at) == 128 then
        local key = text:sub(at + 1, at + 2)
        if key == "\254X" then typed = typed .. "\128" end
        if key == "kb" then typed = typed:gsub("[^\128-\191][\128-\191]*$", "") end
        at = at + 3
      else
        -- Ctrl-V stands before characters that somebody typed with it.
        if text:byte(at) ~= 22 then typed = typed .. text:sub(at, at) end
        at = at + 1
      end
    end
    return typed
  end

  -- In the other registers, a key without a character of its own comes after recording a macro. iv writes it as the
  -- character 128 and then the key as in settings.
  local function with_keys(text)
    -- Ctrl with a letter that some keys stand for in Insert mode, such as Ctrl-W.
    text = text:gsub("\128\252\4(%a)", function(letter) return string.char(letter:upper():byte() - 64) end)
    -- Neovim 0.13 records this after `fx`, and it does nothing.
    text = text:gsub("\128\253.", "")
    return (text:gsub("\128[^\128-\191].", function(key) return "\194\128" .. vim.fn.keytrans(key) end))
  end

  local registers = vim.empty_dict()
  for name in (...):gmatch(".") do
    local info = vim.fn.getreginfo(name)
    if name == "." and info.regcontents then
      info.regcontents = vim.tbl_map(typed_text, info.regcontents)
      -- It also has keys such as Ctrl-W, and we only have the text. Then the case says nothing about it.
      if table.concat(info.regcontents):find("[%z\1-\8\11-\31]") then info.regcontents = { "?" } end
    elseif info.regcontents then
      info.regcontents = vim.tbl_map(with_keys, info.regcontents)
    end
    if info.regcontents and #info.regcontents > 0 then
      -- The kind comes first: `v` for characters, `V` for lines, `^V` and a width for a block.
      registers[name] = info.regtype:gsub("\22", "^V") .. " " .. table.concat(info.regcontents, "\n")
    end
  end
  local line, column = unpack(vim.api.nvim_win_get_cursor(0))
  local start = vim.api.nvim_buf_get_offset(0, line - 1)
  local anchor = vim.fn.getpos("v")
  return {
    text = table.concat(vim.api.nvim_buf_get_lines(0, 0, -1, true), "\n"),
    cursor = start + column,
    anchor = vim.api.nvim_buf_get_offset(0, anchor[2] - 1) + anchor[3] - 1,
    registers = registers,
  }
]]

local function play(case)
  local nvim = vim.fn.jobstart({ vim.v.progpath, "--embed", "--headless", "-n", "-u", "NONE", "-i", "NONE" }, { rpc = true })
  local function ask(...) return vim.rpcrequest(nvim, ...) end
  if case.set ~= "" then ask("nvim_command", "set " .. case.set) end
  -- Without an undo step for it, `u` can't take the text of the case away.
  ask("nvim_command", "set undolevels=-1")
  ask("nvim_buf_set_lines", 0, 0, -1, true, vim.split(case.text, "\n"))
  ask("nvim_command", "set undolevels=1000")
  -- It also counts as a change, and the start as a jump.
  ask("nvim_command", "delmarks! | clearjumps")
  -- The same as if somebody typed. Lua strings can't hold `<` in front of a key's name otherwise.
  ask("nvim_input", case.keys)
  local mode = ask("nvim_get_mode")
  assert(not mode.blocking, "Neovim still waits for a key after: " .. case.keys)
  local result = ask("nvim_exec_lua", describe, { REGISTERS })
  vim.fn.jobstop(nvim)
  result.mode = mode.mode:gsub("Rv", "R")
  if not mode.mode:match("^[vV\22]") then result.anchor = nil end
  return result
end

-- A file of cases has `text:` and `set:` lines. Every other line is keys, pressed on the last text.
local function read_cases(path)
  local cases, text, set = {}, "", ""
  for line in io.lines(path) do
    if line:match("^text: ?") then
      text = line:gsub("^text: ?", ""):gsub("\\n", "\n"):gsub("\\t", "\t")
    elseif line:match("^set: ?") then
      set = line:gsub("^set: ?", "")
    elseif line ~= "" and not line:match("^# ") then
      table.insert(cases, { text = text, set = set, keys = line })
    end
  end
  return cases
end

local expected = assert(io.open(expected_path, "w"))
for _, case in ipairs(read_cases(cases_path)) do
  local result = play(case)
  -- One case a line, always in this order, so that changes are easy to see in Git.
  local parts = {}
  for _, field in ipairs({ "text", "set", "keys" }) do
    table.insert(parts, vim.json.encode(field) .. ":" .. vim.json.encode(case[field]))
  end
  local names = vim.tbl_keys(result.registers)
  table.sort(names)
  local registers = {}
  for _, name in ipairs(names) do
    table.insert(registers, vim.json.encode(name) .. ":" .. vim.json.encode(result.registers[name]))
  end
  table.insert(parts, '"result":' .. vim.json.encode(result.text))
  table.insert(parts, '"cursor":' .. result.cursor)
  table.insert(parts, '"anchor":' .. (result.anchor or "null"))
  table.insert(parts, '"mode":' .. vim.json.encode(result.mode))
  table.insert(parts, '"registers":{' .. table.concat(registers, ",") .. "}")
  expected:write("{", table.concat(parts, ","), "}\n")
end
expected:close()
