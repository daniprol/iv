-- Finds all matches of patterns in real Neovim, and writes down where they are. `judge.sh` runs this for each file in
-- `cases`.
--
--     nvim --headless -u NONE -l judge.lua cases/lines.txt expected/lines.jsonl
--
-- Neovim has no function that says where the groups of a match are. So this calls the same C function as its search does.

local ffi = require("ffi")
ffi.cdef([[
  typedef struct { int32_t line; int32_t column; } Place;
  typedef struct { void *program; Place starts[10]; Place ends[10]; int32_t column; int ignorecase; int32_t last; } Match;
  void *vim_regcomp(const char *pattern, int flags);
  void vim_regfree(void *program);
  int vim_regexec_multi(Match *match, void *window, void *buffer, int32_t line, int32_t column, uint64_t *time, int *late);
  int ignorecase(const char *pattern);
  extern void *curwin;
  extern void *curbuf;
]])

-- From a line and a column, both from 0, to a position in the text. For Neovim, the last line has a newline too, and behind
-- it is one more line. That is the end of our text.
local function position(lines, line, column)
  if line >= #lines then return #table.concat(lines, "\n") end
  local start = 0
  for i = 1, line do start = start + #lines[i] + 1 end
  return start + column
end

-- A match as text: `0-3 \1=0-2` is from 0 to 3, and the first group from 0 to 2.
local function describe(lines, line, match)
  local parts = {}
  for group = 0, 9 do
    local from, to = match.starts[group], match.ends[group]
    if from.column >= 0 and to.column >= 0 then
      local range = position(lines, line + from.line, from.column) .. "-" .. position(lines, line + to.line, to.column)
      table.insert(parts, group == 0 and range or "\\" .. group .. "=" .. range)
    end
  end
  return table.concat(parts, " ")
end

-- The matches that begin in one line, in the way that Neovim's search goes through them.
local function matches_in_line(lines, line, match, found)
  local column, size = 0, #lines[line + 1]
  -- Random patterns can take for ever.
  local time, late = ffi.new("uint64_t[1]", vim.uv.hrtime() + 1e8), ffi.new("int[1]")
  while ffi.C.vim_regexec_multi(match, ffi.C.curwin, ffi.C.curbuf, line + 1, column, time, late) > 0 do
    table.insert(found, describe(lines, line, match))
    local from, to = match.starts[0], match.ends[0]
    -- Some patterns make Neovim find the same match again and again.
    if to.line > 0 or to.column >= size or to.column < column then return end
    if to.column == column and from.column ~= column then return end
    column = to.column
    if from.line == 0 and from.column == column then
      column = column + vim.fn.matchend(lines[line + 1]:sub(column + 1), ".")
    end
    if column >= size then return end
  end
end

-- All matches in the buffer, or nil if the pattern is wrong.
local function matches(lines, pattern)
  if not pcall(vim.fn.searchpos, pattern, "nW", 0, 100) then return nil end
  local match = ffi.new("Match")
  match.program = ffi.C.vim_regcomp(pattern, 1)
  match.ignorecase = ffi.C.ignorecase(pattern)
  local found = {}
  for line = 0, #lines - 1 do matches_in_line(lines, line, match, found) end
  ffi.C.vim_regfree(match.program)
  return found
end

local function set_position(name, lines, at)
  local line = 1
  while at > #lines[line] do
    at = at - #lines[line] - 1
    line = line + 1
  end
  vim.fn.setpos(name, { 0, line, at + 1, 0 })
end

-- `around:` lines have the cursor, marks and the selection: `cursor=3 a=5 v=2-7`.
local function prepare(case)
  local lines = vim.split(case.text, "\n")
  vim.cmd("set ignorecase& smartcase& tabstop&")
  if case.set ~= "" then vim.cmd("set " .. case.set) end
  vim.cmd("delmarks!")
  local replacement = case.around:match("replacement=(%S+)")
  if replacement then
    vim.api.nvim_buf_set_lines(0, 0, -1, true, { "x" })
    vim.cmd("s/x/" .. replacement .. "/")
  end
  vim.api.nvim_buf_set_lines(0, 0, -1, true, lines)
  vim.api.nvim_win_set_cursor(0, { 1, 0 })
  local kind, first, last = case.around:match("([vV])=(%d+)%-(%d+)")
  if kind then
    set_position(".", lines, tonumber(first))
    vim.cmd("normal! " .. kind)
    set_position(".", lines, tonumber(last) - 1)
    vim.cmd("normal! \27")
  end
  for name, at in case.around:gmatch("(%w+)=(%d+)%f[%s%z]") do
    if name ~= "replacement" then set_position(name == "cursor" and "." or "'" .. name, lines, tonumber(at)) end
  end
  return lines
end

local function read_cases(path)
  local cases, now = {}, { text = "", set = "", around = "" }
  for line in io.lines(path) do
    local key, value = line:match("^(%l+): ?(.*)")
    if now[key] then
      now[key] = value
      if key == "text" then now.text = value:gsub("\\n", "\n"):gsub("\\t", "\t"):gsub("\\r", "\r"):gsub("\\e", "\27") end
      if key == "text" then now.set, now.around = "", "" end
    elseif line ~= "" and not line:match("^# ") then
      table.insert(cases, { text = now.text, set = now.set, around = now.around, pattern = line })
    end
  end
  return cases
end

local expected = assert(io.open(_G.arg[2], "w"))
for _, case in ipairs(read_cases(_G.arg[1])) do
  local lines = prepare(case)
  local found = matches(lines, case.pattern)
  -- Random patterns only count where both engines of Neovim agree. Else nobody can say what is right.
  local agree = true
  if _G.arg[1]:find("random") then
    local old, new = matches(lines, "\\%#=1" .. case.pattern), matches(lines, "\\%#=2" .. case.pattern)
    agree = vim.deep_equal(old, new)
  end
  if agree then
    -- One case a line, always in this order, so that changes are easy to see in Git.
    local parts = {}
    for _, field in ipairs({ "text", "set", "around", "pattern" }) do
      if case[field] ~= "" then table.insert(parts, vim.json.encode(field) .. ":" .. vim.json.encode(case[field])) end
    end
    table.insert(parts, '"matches":' .. (found and (#found == 0 and "[]" or vim.json.encode(found)) or "null"))
    expected:write("{", table.concat(parts, ","), "}\n")
  end
end
expected:close()
