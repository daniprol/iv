-- Turns lines into comments, and back.
--
--   gcc          this line, or 3gcc for three lines
--   gc and a motion, such as gcj or gcG
--   gc           in visual mode: the selected lines
--
-- To use it, copy this file to ~/.config/iv/lua/comment.lua and write in your init.lua:
--
--   require("comment")
--
-- iv has `gc` and `gcc` itself. This is how a script does the same.

-- How comments look, by the ending of the file. `%s` is the line.
local styles = {
  ["# %s"] = { "py", "sh", "bash", "zsh", "rb", "toml", "yml", "yaml", "conf", "cmake", "mk", "nix", "pl", "r", "tf" },
  ["-- %s"] = { "lua", "sql", "hs", "elm" },
  ["// %s"] = { "blood", "c", "h", "cpp", "hpp", "cs", "go", "java", "js", "jsx", "ts", "tsx", "kt", "rs", "swift", "zig", "scala", "php" },
  ["/* %s */"] = { "css" },
  ["<!-- %s -->"] = { "html", "md", "xml", "svg", "vue" },
  ['" %s'] = { "vim" },
}

local style_of = {}
for style, endings in pairs(styles) do
  for _, ending in ipairs(endings) do style_of[ending] = style end
end

-- What stands before and after the text of a comment.
local function marks(buffer)
  local ending = (buffer:path() or ""):match("%.(%w+)$")
  return (style_of[ending] or "# %s"):match("^(.-) ?%%s ?(.-)$")
end

local function is_comment(line, before, after)
  local text = line:match("^%s*(.-)%s*$")
  return text:sub(1, #before) == before and (after == "" or text:sub(-#after) == after)
end

-- The smallest indent of the lines, so that all comment signs stand in one column.
local function smallest_indent(lines)
  local smallest
  for _, line in ipairs(lines) do
    local indent = #line:match("^%s*")
    if line:find("%S") and (not smallest or indent < smallest) then smallest = indent end
  end
  return smallest or 0
end

-- What to change in a line that starts at `start`, to make a comment of it.
local function add(changes, line, start, indent, before, after)
  local from, to = start + indent, start + #line
  changes[#changes + 1] = { from, from, before .. " " }
  if after ~= "" then changes[#changes + 1] = { to, to, " " .. after } end
end

-- The same, to make a normal line of a comment. The space next to each sign goes away too.
local function remove(changes, line, start, before, after)
  local from = start + #line:match("^%s*")
  local to = start + #line:match("^(.-)%s*$")
  local space = line:sub(from - start + #before + 1, from - start + #before + 1) == " " and 1 or 0
  changes[#changes + 1] = { from, from + #before + space, "" }
  if after ~= "" then
    local space = line:sub(to - start - #after, to - start - #after) == " " and 1 or 0
    changes[#changes + 1] = { to - #after - space, to, "" }
  end
end

-- Every line that isn't blank is a comment already? Then the signs go away, and otherwise all lines get them.
local function toggle(buffer, first, last)
  local before, after = marks(buffer)
  local lines = buffer:lines(first, last)
  local all_comments = true
  for _, line in ipairs(lines) do
    if line:find("%S") and not is_comment(line, before, after) then all_comments = false end
  end

  local changes, indent, start = {}, smallest_indent(lines), buffer:line_start(first)
  for _, line in ipairs(lines) do
    if line:find("%S") then
      if all_comments then remove(changes, line, start, before, after)
      else add(changes, line, start, indent, before, after) end
    end
    start = start + #line + 1
  end
  buffer:change(changes)
end

local function toggle_ranges(ranges)
  local buffer = iv.api.buffer()
  -- From the last to the first, so that the earlier ones stay where they are.
  for i = #ranges, 1, -1 do
    local start, stop = ranges[i][1], ranges[i][2]
    toggle(buffer, buffer:line_at(start), buffer:line_at(math.max(start, stop - 1)))
  end
end

iv.keymap.set("n", "gc", function()
  -- `gcc` is for the line, as `dd` is. Vim reads that as g@ twice.
  local key = iv.key()
  local ranges = iv.motion(key == "c" and "g@" or key)
  if ranges then toggle_ranges(ranges) end
end, { desc = "Comment lines" })

iv.keymap.set("v", "gc", function() toggle_ranges(iv.motion()) end, { desc = "Comment the selected lines" })
