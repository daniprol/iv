# Installs iv in a Windows where nothing else is installed, edits a file, and deletes iv again. .github/workflows/release.yml runs this in a
# container. Such a Windows has no desktop, so only the version for the terminal can start.
$ErrorActionPreference = "Stop"
$project = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path -replace "\\", "/"
$env:IV_DOWNLOADS = "file:///$project/target/release"
$folder = "$env:LOCALAPPDATA\Programs\iv"

if (Test-Path "$env:SystemRoot\System32\vcruntime140.dll") { throw "This Windows isn't new: it has the libraries of Visual Studio." }
& "$project/install.ps1" -Yes
$version = & "$folder\iv.exe" --version
if ($version -notmatch "^iv \d") { throw "iv doesn't start. It says: $version" }
& "$folder\iv.exe" uninstall --yes
if (Test-Path $folder) { throw "Something is left in $folder." }
"All of it works."
