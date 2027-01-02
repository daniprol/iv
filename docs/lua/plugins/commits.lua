-- All commits of git, with what each of them has changed.
--
--   :commits      opens the list
--   Enter         types the name of the commit
--   Ctrl-O        checks it out

local function read_commit(line)
  local name, title, about = line:match("^(%S+) (.*)\t(.*)$")
  return { text = title, detail = about, name = name, filetype = "diff" }
end

-- Runs git, and shows what it says if something goes wrong.
local function git(arguments, options)
  local result, problem = iv.run({ "git", unpack(arguments) }, options)
  if not result or result.code ~= 0 then print(problem or result.error_output) end
  return result
end

iv.command("commits", function()
  iv.picker.open({
    title = "Commits",
    items = function(give)
      git({ "log", "--format=%h %s%x09%an, %ar" }, {
        on_lines = function(lines)
          local commits = {}
          for i, line in ipairs(lines) do commits[i] = read_commit(line) end
          return give(commits)
        end,
      })
    end,
    preview = function(commit) return git({ "show", "--stat", "--patch", commit.name }).output end,
    choose = function(commit) iv.api.insert(commit.name) end,
    keys = {
      ["<C-o>"] = { function(commits) git({ "switch", "--detach", commits[1].name }) end, desc = "Check out" },
    },
  })
end, { desc = "Finds a commit by its title, its author or its age." })
