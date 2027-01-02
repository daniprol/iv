"""Branches and stashes in a real repository, and that :gitundo brings them back."""

from git_servers import colleague, commit, make_server, titles
from git_signs import git
from git_status import COMMITTED, make_repository, open_status, quit, state_of, wait_for_page, write


def make_branches(folder):
    """`fix/login` has a commit that `main` doesn't have."""
    project = make_repository(folder)
    git(project, "switch", "-qc", "fix/login")
    commit(project, "src/main.ts", "one\nfixed\nthree\n", "Fix the login")
    git(project, "switch", "-q", "main")
    return project


def branch_of(project):
    return git(project, "branch", "--show-current").strip()


def everything(project):
    """Also the settings of branches, and the stashes."""
    return state_of(project), sorted(git(project, "config", "--local", "--list").splitlines()), git(project, "stash", "list", "--format=%H %gs")


def assert_same(now, before):
    for one, other in zip(now, before):
        assert one == other, f"{one}\n\nwas before\n\n{other}"


def go_to_section(session, title, entry):
    """Unfolds a section, and puts the cursor on one of its lines."""
    session.type(f"/{title}\r\t")
    wait_for_page(session, entry)
    session.type(f"/{entry.replace('/', chr(92) + '/')}\r")


def test_goes_to_a_branch_and_makes_one(iv, folder):
    project = make_branches(folder)
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main", "Branches  2")
    session.type("bb")
    session.wait_for("Go to a branch")
    session.wait_for("Fix the login")
    session.type("\r")
    session.wait_for("You are on fix/login now.")
    wait_for_page(session, "harbor  fix/login", "1 ahead of main")
    session.type("b")
    session.wait_for("start a new one here")
    session.type("n")
    session.wait_for(":gitbranch new")
    session.type("try something else\r")
    session.wait_for("You are on try-something-else now, which is new.")
    assert branch_of(project) == "try-something-else"
    # The same from a text, with a name.
    session.type("q:gitswitch main\r")
    session.wait_for("You are on main now.")
    session.type(":gitswitch nothing\r")
    session.wait_for("There is no branch nothing.")
    session.type("n")
    session.wait_for("You are on nothing now, which is new.")
    quit(session)


def test_a_branch_that_is_only_on_the_server(iv, folder):
    project = make_server(folder)
    git(project, "push", "-q", "origin", "main:feat/map")
    git(project, "fetch", "-q")
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main")
    session.type("bb")
    session.wait_for("origin/feat/map")
    session.type("map\r")
    session.wait_for("You are on feat/map now.")
    assert git(project, "rev-parse", "--abbrev-ref", "@{upstream}") == "origin/feat/map\n"
    session.type(":gitswitch main\r")
    session.wait_for("You are on main now.")
    git(project, "branch", "-D", "feat/map")
    session.type(":gitswitch origin/feat/map\r")
    session.wait_for("You are on feat/map now.")
    quit(session)


def test_changes_that_are_in_the_way(iv, folder):
    for key, expected in [("z", "one\nfixed\nthree\n"), ("a", "zero\none\nfixed\nthree\n")]:
        place = folder / key
        place.mkdir()
        project = make_branches(place)
        write(project, "src/main.ts", "zero\n" + COMMITTED["src/main.ts"])
        write(project, "new.txt", "new\n")
        session = open_status(iv, place, project)
        wait_for_page(session, "Not staged  2 files")
        session.type(":gitswitch fix/login\r")
        session.wait_for("Your changes in src/main.ts are in the way.")
        session.type(key)
        session.wait_for("You are on fix/login now.")
        assert branch_of(project) == "fix/login"
        assert (project / "src/main.ts").read_text() == expected
        if key == "z":
            assert not (project / "new.txt").exists()
            session.type("zp")
            import time, subprocess
            began = time.perf_counter()
            try:
                session.wait_for("Your changes are back.", 4)
            except AssertionError:
                print("SLOW", session.picture())
                print(subprocess.run(["powershell", "-c", "Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'git|sh|iv' } | Select-Object ProcessId,ParentProcessId,CreationDate,CommandLine | Format-List | Out-String -Width 300"], capture_output=True, text=True).stdout)
                session.wait_for("Your changes are back.", 40)
            print("POP", time.perf_counter() - began)
            assert (project / "src/main.ts").read_text() == "zero\none\nfixed\nthree\n" and (project / "new.txt").exists()
        quit(session)


def test_takes_changes_along_into_a_conflict(iv, folder):
    project = make_branches(folder)
    write(project, "src/main.ts", "one\nmine\nthree\n")
    before = everything(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  1 file")
    session.type(":gitswitch fix/login along\r")
    session.wait_for("Conflict 1 of 1")
    session.type(" gg")
    wait_for_page(session, "harbor  fix/login", "Conflicts  1 file")
    session.type("U")
    session.wait_for("Your changes are as they were before you have switched.")
    assert_same(everything(project), before)
    quit(session)


def test_deletes_a_branch_and_brings_it_back(iv, folder):
    project = make_server(folder)
    git(project, "switch", "-qc", "fix/login")
    commit(project, "a.txt", "a\n", "Fix the login")
    git(project, "push", "-q", "--set-upstream", "origin", "fix/login")
    commit(project, "b.txt", "b\n", "Not pushed")
    git(project, "switch", "-q", "main")
    before = everything(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main", "Branches  2")
    go_to_section(session, "Branches", "fix/login")
    session.type("x")
    session.wait_for("fix/login is deleted, with 1 commit that is nowhere else. U brings it back.")
    wait_for_page(session, "Branches  1")
    assert git(project, "branch", "--format=%(refname:short)") == "main\n"
    session.type("U")
    session.wait_for("fix/login is there again.")
    assert_same(everything(project), before)
    wait_for_page(session, "Branches  2")
    # The branch where we are can't go.
    session.type(":gitbranch delete main\r")
    session.wait_for("Git says:")
    session.type(":gitbranch delete nothing\r")
    session.wait_for("There is no branch nothing.")
    assert_same(everything(project), before)
    # On the server too. That needs a yes.
    session.type("/fix\\/login\r\r")
    session.wait_for("delete it here and on the server")
    session.type("D")
    session.wait_for("Nobody can undo this there.")
    session.type("y")
    session.wait_for("fix/login is deleted here and on origin")
    assert git(folder / "server.git", "branch", "--format=%(refname:short)") == "main\n"
    quit(session)


def test_a_branch_from_main_never_deletes_main_on_the_server(iv, folder):
    project = make_server(folder)
    git(project, "branch", "-q", "--track", "fix", "origin/main")
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main")
    session.type(":gitbranch! delete fix everywhere\r")
    session.wait_for("fix isn't on a server.")
    assert titles(folder / "server.git") == ["Begin"]
    quit(session)


def test_renames_a_branch_and_takes_it_back(iv, folder):
    project = make_server(folder)
    before = everything(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main")
    session.type("br")
    session.wait_for(":gitbranch rename main")
    session.type("trunk\r")
    session.wait_for("The branch is called trunk now.")
    wait_for_page(session, "harbor  trunk")
    session.type("U")
    session.wait_for("The branch has its old name again.")
    assert_same(everything(project), before)
    quit(session)


def test_merges_a_branch_and_takes_it_back(iv, folder):
    project = make_branches(folder)
    commit(project, "a.txt", "a\n", "On main")
    before = everything(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "harbor  main", "Branches  2")
    go_to_section(session, "Branches", "fix/login")
    session.type("bm")
    session.wait_for("Merged fix/login into this branch.")
    assert titles(project)[0] == "Merge branch 'fix/login'"
    session.type("U")
    session.wait_for("Everything is as it was before fix/login was merged.")
    assert_same(everything(project), before)
    quit(session)


def change_files(project):
    write(project, "src/main.ts", "one\nTWO\nthree\n")
    git(project, "add", "src/main.ts")
    write(project, "docs/read me.md", "# Read\n\nMore.\n")
    write(project, "src/new [1].ts", "new\n")


def test_puts_changes_away_and_brings_them_back(iv, folder):
    project = make_repository(folder)
    change_files(project)
    before = everything(project)
    changes = git(project, "status", "--porcelain")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  2 files", "Staged  1 file")
    session.type("zz")
    session.wait_for("All changes are in a stash. z p brings it back.")
    wait_for_page(session, "Nothing has changed since the last commit.", "Stashes  1")
    away = everything(project)
    session.type("zp")
    session.wait_for("Your changes are back.")
    assert_same(everything(project), before)
    session.type("U")
    session.wait_for("The stash is there again")
    assert_same(everything(project), away)
    session.type("za")
    session.wait_for("The stash stays.")
    assert git(project, "status", "--porcelain") == changes
    assert git(project, "stash", "list") != ""
    session.type("U")
    session.wait_for("The stash is there again")
    assert_same(everything(project), away)
    quit(session)


def test_deletes_a_stash_and_brings_it_back(iv, folder):
    project = make_repository(folder)
    for name in ["old", "new"]:
        write(project, "src/main.ts", f"{name}\n")
        git(project, "stash", "push", "-qm", name)
    before = git(project, "stash", "list", "--format=%H %gs")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Stashes  2")
    go_to_section(session, "Stashes", "On main: new")
    session.type("Vjx")
    session.wait_for("2 stashes are deleted. U brings them back.")
    assert git(project, "stash", "list") == ""
    session.type("U")
    session.wait_for("2 stashes are there again.")
    assert git(project, "stash", "list", "--format=%H %gs") == before
    # Enter shows what is in it, and a branch can begin with it.
    wait_for_page(session, "Stashes  2")
    session.type("/On main: old\r\r")
    session.wait_for("src/main.ts")
    session.wait_for("old")
    session.type(" gg")
    wait_for_page(session, "Stashes  2")
    session.type("/On main: old\rzb")
    session.wait_for(":gitstash branch")
    session.type("from stash\r")
    session.wait_for("You are on from-stash now, with what was in the stash.")
    assert branch_of(project) == "from-stash" and (project / "src/main.ts").read_text() == "old\n"
    session.type("U")
    session.wait_for("The stash is there again, and you are where you were.")
    assert branch_of(project) == "main" and git(project, "stash", "list", "--format=%gs").count("\n") == 2
    quit(session)


def test_puts_only_some_of_it_away(iv, folder):
    project = make_repository(folder)
    change_files(project)
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  2 files", "Staged  1 file")
    session.type("zs")
    session.wait_for("What was staged is in a stash.")
    wait_for_page(session, "nothing yet", "Not staged  2 files")
    session.type("zp")
    session.wait_for("Your changes are back.")
    wait_for_page(session, "Staged  1 file")
    session.type("zu")
    session.wait_for("Only what is staged is left.")
    assert git(project, "status", "--porcelain") == "M  src/main.ts\n"
    session.type("zp")
    session.wait_for("Your changes are back.")
    wait_for_page(session, "Not staged  2 files")
    session.type("/new\rz")
    session.wait_for("only the files at the cursor")
    session.type("f")
    session.wait_for("new [1].ts is in a stash.")
    assert git(project, "status", "--porcelain") == ' M "docs/read me.md"\nM  src/main.ts\n'
    session.type(":gitstash name half a day\r")
    session.wait_for('All changes are in the stash "half a day".')
    quit(session)


def test_a_stash_that_does_not_fit_any_more(iv, folder):
    project = make_repository(folder)
    write(project, "src/main.ts", "one\nstashed\nthree\n")
    git(project, "stash", "push", "-q")
    write(project, "src/main.ts", "one\nunsaved work\nthree\n")
    session = open_status(iv, folder, project)
    wait_for_page(session, "Not staged  1 file", "Stashes  1")
    session.type("zp")
    session.wait_for("Your changes in src/main.ts are in the way. Commit them first.")
    git(project, "commit", "-qam", "Another")
    session.type("zp")
    session.wait_for("Conflict 1 of 1")
    assert git(project, "stash", "list") != ""
    quit(session)


def test_follows_a_rename_to_the_server(iv, folder):
    project = make_server(folder)
    colleague(folder)
    session = open_status(iv, folder, project, ["src/main.ts"], keys="")
    session.wait_for("three")
    session.type(" gbr")
    session.wait_for(":gitbranch rename")
    session.type("trunk\r")
    session.wait_for("The branch is called trunk now.")
    session.type(" gpp")
    session.wait_for("Pushed to origin/trunk, which is new there.")
    assert titles(folder / "server.git", "trunk") == ["Begin"]
    quit(session)
