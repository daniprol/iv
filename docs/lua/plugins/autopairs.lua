-- Types the second bracket or quote for you, while you are in insert mode.
--
--   (            gives ( ) with the cursor inside
--   )            goes over a ) that is there already
--   Backspace    between ( and ) deletes both
--   Enter        between { and } opens an indented line
--
-- To use it, copy this file to ~/.config/iv/lua/autopairs.lua and write in your init.lua:
--
--   require("autopairs")

local brackets = { ["("] = ")", ["["] = "]", ["{"] = "}" }
local quotes = { '"', "'", "`" }

-- The characters before and after the cursor. Empty at the ends of the text.
local function neighbours()
  local buffer, cursor = iv.api.buffer(), iv.api.window():cursor()
  local line = buffer:line_at(cursor)
  local text, column = buffer:line(line), cursor - buffer:line_start(line)
  return text:sub(column, column), text:sub(column + 1, column + 1)
end

local function is_word(character) return character:find("[%w_\128-\255]") ~= nil end

-- Types both, and goes back between them. After Ctrl-G U, moving the cursor doesn't end the step for undo.
local function type_pair(open, close) iv.api.press(open .. close .. "<C-g>U<Left>") end

local function step_over() iv.api.press("<C-g>U<Right>") end

for open, close in pairs(brackets) do
  iv.keymap.set("i", open, function()
    local _, after = neighbours()
    -- Right before a word, somebody wants to put the brackets around it.
    if is_word(after) then iv.api.press(open) else type_pair(open, close) end
  end, { desc = "Type " .. open .. close })

  iv.keymap.set("i", close, function()
    local _, after = neighbours()
    if after == close then step_over() else iv.api.press(close) end
  end, { desc = "Type " .. close .. ", or go over it" })
end

for _, quote in ipairs(quotes) do
  iv.keymap.set("i", quote, function()
    local before, after = neighbours()
    if after == quote then step_over()
    -- After a word, it's an apostrophe or the end of a text.
    elseif is_word(before) or is_word(after) or before == quote then iv.api.press(quote)
    else type_pair(quote, quote) end
  end, { desc = "Type " .. quote .. quote })
end

local function is_pair(before, after)
  if before == "" then return false end
  return brackets[before] == after or (before == after and table.concat(quotes):find(before, 1, true) ~= nil)
end

iv.keymap.set("i", "<BS>", function()
  local before, after = neighbours()
  iv.api.press(is_pair(before, after) and "<Del><BS>" or "<BS>")
end, { desc = "Delete, and the second of two brackets too" })

iv.keymap.set("i", "<CR>", function()
  local before, after = neighbours()
  if not brackets[before] or brackets[before] ~= after then return iv.api.press("<CR>") end
  local buffer, cursor = iv.api.buffer(), iv.api.window():cursor()
  local indent = buffer:line(buffer:line_at(cursor)):match("^%s*")
  local inside = "\n" .. indent .. (indent:find("\t") and "\t" or "    ")
  buffer:replace(cursor, cursor, inside .. "\n" .. indent)
  iv.api.window():set_cursor(cursor + #inside)
end, { desc = "Start a new line, and indent between brackets" })
