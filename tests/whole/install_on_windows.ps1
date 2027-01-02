# Installs, updates and deletes iv on Windows as a person would, from the downloads in target\release.
#
#     powershell -File tests/whole/install_on_windows.ps1
#
# It uses the real PATH, start menu and registry, because there are no others. At the end, all of it is as before.
$ErrorActionPreference = "Stop"
$project = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$downloads = "$project\target\release"
$folder = "$env:LOCALAPPDATA\Programs\iv"
$shortcut = "$([Environment]::GetFolderPath('Programs'))\iv.lnk"
$entry = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\iv"
if (Test-Path $folder) { throw "iv is installed here already. Run this on a computer without it." }

function Assert([bool]$isTrue, [string]$what) { if (!$isTrue) { throw "This isn't true: $what" }; "ok $what" }
# The way that the command in README.md runs it, where no file has the script.
function Install([hashtable]$options = @{ Yes = $true }) {
    & ([scriptblock]::Create([IO.File]::ReadAllText("$project\install.ps1"))) @options 6>&1 | Out-String
}
function Get-UserPath { [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey("Environment").GetValue("Path", "", "DoNotExpandEnvironmentNames") }

# Something that has to stay as it is.
$variables = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey("Environment")
$first_path = $variables.GetValue("Path", $null, "DoNotExpandEnvironmentNames")
$variables.SetValue("Path", "%USERPROFILE%\mine;C:\other", "ExpandString")
$env:IV_DOWNLOADS = "file:///$($downloads -replace '\\', '/')"
try {
    $script = [IO.File]::ReadAllText("$project\install.ps1")
    Assert ($script -cnotmatch "[^\x00-\x7F]") "the installer has only English characters"

    $output = Install
    $output
    Assert ($output -match "is installed\.") "it installs iv"
    # Colours cut its lines into pieces.
    $logo = [IO.File]::ReadAllText("$project\art\logo.txt") -replace "\s"
    Assert (($output -replace "\s").Contains($logo)) "it shows the logo"
    $version = & "$folder\iv.exe" --version
    Assert ((& "$folder\iv-window.exe" --version | Out-String).Trim() -eq $version) "both programs start"
    Assert ((Get-UserPath) -eq "%USERPROFILE%\mine;C:\other;$folder") "iv is in the PATH, and the rest of it is the same"
    Assert ((New-Object -ComObject WScript.Shell).CreateShortcut($shortcut).TargetPath -eq "$folder\iv-window.exe") "it is in the start menu"
    Assert ((Get-ItemProperty $entry).DisplayVersion -eq ($version -replace "^iv ")) "Windows lists it among the apps"

    Assert ((Install) -match "there is nothing newer") "it does nothing if iv is new already"
    Assert ((& "$folder\iv.exe" update --yes | Out-String) -match "nothing newer") "iv update asks for a newer version"

    Move-Item "$folder\uninstall.ps1" "$folder\away"
    Assert ((Install) -match "something else") "it leaves folders of others alone"
    Move-Item "$folder\away" "$folder\uninstall.ps1"

    $checksums = [IO.File]::ReadAllText("$downloads\checksums.txt")
    Copy-Item "$env:SystemRoot\System32\where.exe" "$folder\iv.exe"
    [IO.File]::WriteAllText("$downloads\checksums.txt", ("0" * 64) + $checksums.Substring(64))
    try { Assert ((Install) -match "damaged") "it refuses a damaged download" } finally { [IO.File]::WriteAllText("$downloads\checksums.txt", $checksums) }

    # Somebody works in a window meanwhile.
    $window = Start-Process "$folder\iv-window.exe" -PassThru
    Start-Sleep 2
    Assert ((Install) -match "is installed\.") "it replaces an iv that doesn't start, while a window of iv is open"
    Assert ((& "$folder\iv.exe" --version) -eq $version) "and then iv starts"
    Assert (!$window.HasExited) "the window stays open"

    $output = & "$folder\iv.exe" uninstall --yes | Out-String
    $output
    Assert ($output -match "iv is gone") "iv uninstall works while iv runs"
    if (!$window.HasExited) { $window.Kill() }
    Assert (!(Test-Path $folder)) "its folder is gone"
    Assert (!(Test-Path $shortcut) -and !(Test-Path $entry)) "the start menu and the list of apps are as before"
    Assert ((Get-UserPath) -eq "%USERPROFILE%\mine;C:\other") "the PATH is as before"
    "All of it works."
} finally {
    if ($null -eq $first_path) { $variables.DeleteValue("Path") } else { $variables.SetValue("Path", $first_path, "ExpandString") }
}
