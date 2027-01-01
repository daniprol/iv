-- Brackets and quotes around a text: adds, changes and deletes them.
--
--   ysw)         puts ( ) around a word. ys takes any motion
--   yss"         puts " " around the line
--   ds(          deletes the ( ) around the cursor
--   cs"'         makes '..' of ".."
--   S}           in visual mode: puts { } around what is selected
--
-- An opening bracket adds spaces inside: ysw( gives ( word ).
--
-- To use it, copy this file to ~/.config/iv/lua/surround.lua and write in your init.lua:
--
--   require("surround")

local brackets = { ["("] = ")", ["["] = "]", ["{"] = "}", ["<"] = ">" }
local opening = {}
for open, close in pairs(brackets) do opening[close] = open end

-- What to put before and after a text for a key.
local function signs(key)
  if brackets[key] then return key .. " ", " " .. brackets[key] end
  if opening[key] then return opening[key], key end
  return key, key
end

-- The place of the bracket that belongs to the one we are in, in `text` from `from` on. `step` is how much an
-- opening one counts.
local function matching(text, from, deeper, back)
  local depth, at = 0, from
  while true do
    at = text:find("[%" .. deeper .. "%" .. back .. "]", at)
    if not at then return nil end
    if text:sub(at, at) == deeper then depth = depth + 1
    elseif depth == 0 then return at
    else depth = depth - 1 end
    at = at + 1
  end
end

-- The positions of the two brackets around the cursor.
local function find_brackets(buffer, cursor, open, close)
  -- If the cursor is on the opening bracket, that is the one.
  local text = buffer:text()
  local on_open = text:sub(cursor + 1, cursor + 1) == open
  local before = text:sub(1, on_open and cursor + 1 or cursor):reverse()
  local back = matching(before, 1, close, open)
  local forward = matching(text, on_open and cursor + 2 or cursor + 1, open, close)
  if not back or not forward then return nil end
  return #before - back, forward - 1
end

-- The positions of the two quotes around the cursor. They are always on one line.
local function find_quotes(buffer, cursor, quote)
  local number = buffer:line_at(cursor)
  local line, line_start = buffer:line(number), buffer:line_start(number)
  local column = cursor - line_start + 1
  local open = line:find(quote, 1, true)
  while open do
    local close = line:find(quote, open + 1, true)
    if not close then return nil end
    if column <= close then
      if column < open then return nil end
      return line_start + open - 1, line_start + close - 1
    end
    open = line:find(quote, close + 1, true)
  end
end

-- The two signs around each cursor that has them.
local function find_all(key)
  local buffer, found = iv.api.buffer(), {}
  local open = opening[key] or key
  for _, selection in ipairs(iv.api.window():selections()) do
    local start, stop
    if brackets[open] then start, stop = find_brackets(buffer, selection[2], open, brackets[open])
    else start, stop = find_quotes(buffer, selection[2], key) end
    if start then found[#found + 1] = { start, stop } end
  end
  return found
end

-- Puts something else in the place of the two signs.
local function replace_all(found, before, after)
  local changes = {}
  for _, place in ipairs(found) do
    changes[#changes + 1] = { place[1], place[1] + 1, before }
    changes[#changes + 1] = { place[2], place[2] + 1, after }
  end
  iv.api.buffer():change(changes)
end

local function add(ranges, shape)
  if not ranges then return end
  local key = iv.key()
  if key == "<Esc>" then return end
  local before, after = signs(key == "<lt>" and "<" or key)
  local buffer, changes = iv.api.buffer(), {}
  for _, range in ipairs(ranges) do
    local start, stop = range[1], range[2]
    -- The newline at the end of whole lines, and the blanks after a word, stay outside.
    if shape ~= "block" then stop = start + #buffer:text(start, stop):match("^(.-)%s*$") end
    if shape == "lines" then start = start + #buffer:text(start, stop):match("^%s*") end
    changes[#changes + 1] = { start, start, before }
    changes[#changes + 1] = { stop, stop, after }
  end
  buffer:change(changes)
end

iv.keymap.set("n", "ys", function()
  local key = iv.key()
  add(iv.motion(key == "s" and "g@" or key))
end, { desc = "Surround with brackets or quotes" })

iv.keymap.set("v", "S", function() add(iv.motion()) end, { desc = "Surround what is selected" })

iv.keymap.set("n", "ds", function()
  replace_all(find_all(iv.key()), "", "")
end, { desc = "Delete brackets or quotes around the cursor" })

iv.keymap.set("n", "cs", function()
  local old, new = iv.key(), iv.key()
  if old == "<Esc>" or new == "<Esc>" then return end
  replace_all(find_all(old), signs(new))
end, { desc = "Change brackets or quotes around the cursor" })
