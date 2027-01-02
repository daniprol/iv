# Installs iv on Windows, or updates it. It asks before it changes anything. On macOS and Linux, install.sh does this.
#
#     irm https://github.com/daniprol/iv/releases/latest/download/install.ps1 | iex
#
# `iv update` runs the newest version of this script too, so updating and installing are the same.
# It runs in the PowerShell that every Windows has, version 5.1. That one reads a script from the internet wrongly if it has other
# characters than those of English, so there are none here.
param(
    # Doesn't ask, for scripts.
    [switch]$Yes,
    # Where iv goes. It gets this folder for itself.
    [string]$Folder = "$env:LOCALAPPDATA\Programs\iv"
)

# Everything is in functions, and the last lines call them. So if the download of this script breaks off, nothing runs.
function Install-Iv {
    $ErrorActionPreference = "Stop"
    # Tests install from a folder on this computer.
    $downloads = if ($env:IV_DOWNLOADS) { $env:IV_DOWNLOADS } else { "https://github.com/daniprol/iv/releases/latest/download" }
    if (![Environment]::Is64BitOperatingSystem) { throw "iv needs a Windows with 64 bits." }

    # The list of checksums also says which version is the newest. A line is: CHECKSUM  iv-0.1.0-windows-x86_64.zip
    # Windows on ARM runs the same program.
    $line = Get-Download "$downloads/checksums.txt" | Where-Object { $_ -match "^(\w+)\s+(iv-(.+)-windows-x86_64\.zip)$" }
    if (!$line) { throw "The newest version of iv has no download for Windows." }
    [void]($line -match "^(\w+)\s+(iv-(.+)-windows-x86_64\.zip)$")
    $checksum, $archive, $version = $Matches[1], $Matches[2], $Matches[3]

    $current = ""
    if (Test-Path "$Folder\uninstall.ps1") {
        # One that doesn't start is replaced like any other.
        $current = try { & "$Folder\iv.exe" --version } catch { "" }
        if (!$current) { $current = "an iv that doesn't start" }
    } elseif ((Test-Path $Folder) -and (Get-ChildItem -Force $Folder)) {
        throw "There is something else in $Folder already. Move it away, or choose another place with -Folder."
    }
    if ($current -eq "iv $version") { "You have iv $version, and there is nothing newer."; return }
    if (!$current) { Show-Logo }
    $question = if ($current) { "You have $current, in $Folder. Replace it with iv $version?" } else { "Install iv $version in $Folder?" }
    if (!(Confirm-Step $question)) { throw "Nothing was changed." }

    # Next to the old one, so that replacing it can't stop halfway because the disk is full.
    $unpacked = "$Folder.new"
    if (Test-Path $unpacked) { Remove-Item -Recurse -Force $unpacked }
    [void](New-Item -ItemType Directory -Force $unpacked)
    try {
        "Getting iv $version."
        Get-Download "$downloads/$archive" "$unpacked\$archive"
        if ((Get-FileHash "$unpacked\$archive").Hash -ne $checksum) { throw "The download is damaged. Please try again." }
        # Without its bar, this takes a tenth of the time.
        $ProgressPreference = "SilentlyContinue"
        Expand-Archive "$unpacked\$archive" $unpacked
        Remove-Item "$unpacked\$archive"
        $says = try { & "$unpacked\iv.exe" --version } catch { "" }
        if ($says -ne "iv $version") { throw "iv $version doesn't run on this computer, so nothing was changed." }
        Move-Files $unpacked $Folder
    } finally {
        if (Test-Path $unpacked) { Remove-Item -Recurse -Force $unpacked }
    }
    Add-ToSystem $Folder $version
    "iv $version is installed."
    if (!$current) { "Open a new terminal, and start it: iv notes.txt" }
    "In a window: iv --window notes.txt, or iv in the start menu."
}

# Downloads a file, or answers the lines of a text. Every Windows since 2018 has curl.exe, which is much faster here than PowerShell.
function Get-Download([string]$address, [string]$file = "") {
    if ($file) { & curl.exe -fL --progress-bar $address -o $file } else { & curl.exe -fsSL $address }
    if ($LASTEXITCODE) { throw "Can't download $address." }
}

# Enter means yes.
function Confirm-Step([string]$question) {
    if ($Yes) { return $true }
    if ([Console]::IsInputRedirected) { throw "Nobody can answer here. Use -Yes to install without a question." }
    (Read-Host "$question [Y/n]") -in "", "y", "yes"
}

# Windows doesn't replace a program that runs, such as the iv that somebody updates from. But it can get another name.
function Move-Files([string]$from, [string]$to) {
    [void](New-Item -ItemType Directory -Force $to)
    # From the last update. Those that still run stay until the next one.
    Remove-Item "$to\*.old" -ErrorAction SilentlyContinue
    foreach ($file in Get-ChildItem $from) {
        $place = Join-Path $to $file.Name
        if ($file.PSIsContainer) {
            if (Test-Path $place) { Remove-Item -Recurse -Force $place }
        } elseif (Test-Path $place) {
            Move-Item -Force $place "$place.$([Guid]::NewGuid().ToString('N')).old"
        }
        Move-Item $file.FullName $place
    }
    Remove-Item "$to\*.old" -ErrorAction SilentlyContinue
}

# The start menu, the PATH, and the list of apps in the settings of Windows. uninstall.ps1 takes all of it away again.
function Add-ToSystem([string]$folder, [string]$version) {
    $shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut("$([Environment]::GetFolderPath('Programs'))\iv.lnk")
    $shortcut.TargetPath = "$folder\iv-window.exe"
    $shortcut.WorkingDirectory = $env:USERPROFILE
    $shortcut.Description = "A text editor"
    $shortcut.Save()

    # Read and written as it is, since parts such as %USERPROFILE% have to stay.
    $variables = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey("Environment")
    $path = [string]$variables.GetValue("Path", "", "DoNotExpandEnvironmentNames")
    if (($path -split ";") -notcontains $folder) {
        $variables.SetValue("Path", (@($path -split ";" | Where-Object { $_ }) + $folder) -join ";", "ExpandString")
        # Tells other programs that the variables have changed. Only this function of .NET does, so it sets one and deletes it.
        [Environment]::SetEnvironmentVariable("IV_INSTALLED", "1", "User")
        [Environment]::SetEnvironmentVariable("IV_INSTALLED", $null, "User")
        $env:Path += ";$folder"
    }
    $variables.Close()

    $app = New-Item -Force "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\iv"
    $values = @{
        DisplayName = "iv"; DisplayVersion = $version; DisplayIcon = "$folder\iv-window.exe"; Publisher = "iv"
        InstallLocation = $folder; UninstallString = "`"$folder\iv.exe`" uninstall"; URLInfoAbout = "https://github.com/daniprol/iv"
    }
    foreach ($name in $values.Keys) { [void]($app | New-ItemProperty -Name $name -Value $values[$name]) }
    foreach ($name in "NoModify", "NoRepair") { [void]($app | New-ItemProperty -Name $name -Value 1 -PropertyType DWord) }
}

# The same as art/logo.txt. A test compares them.
function Show-Logo {
    $rows = "  _#_", " #####", "  ^^^", "#####   ###     ###", "  ###   ^##_   _##^", "  ###    ^##_ _##^", "  ###     ^##_##^", "#######    #####  #######"
    ""
    for ($i = 0; $i -lt $rows.Count; $i++) {
        $row = $rows[$i].Replace("#", [string][char]0x2588).Replace("_", [string][char]0x2584).Replace("^", [string][char]0x2580)
        # The sun and the cursor are red.
        $red = if ($i -lt 3) { 0 } elseif ($i -eq 7) { 18 } else { $row.Length }
        Write-Host $row.Substring(0, $red) -NoNewline
        Write-Host $row.Substring($red) -ForegroundColor DarkRed
    }
    ""
}

try { Install-Iv } catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    # From `irm | iex`, this would close the window of whoever runs it.
    if ($PSCommandPath) { exit 1 }
}
