# Builds iv for Windows, and packs it in target\release as a download for install.ps1. tools/package.sh does it for the other systems.
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
function Invoke-Checked { & $args[0] $args[1..($args.Count - 1)]; if ($LASTEXITCODE) { throw "This failed: $args" } }

$folder = "target\release"
if (Test-Path $folder) { Remove-Item -Recurse -Force $folder }
[void](New-Item -ItemType Directory "$folder\iv\licences")
# Otherwise, it would need a processor from about 2013 or later.
$env:BLOOD_CPU = "generic"
Invoke-Checked blood build app.main --release -o "$folder\iv\iv.exe"
Invoke-Checked blood build app_window.main --release -o "$folder\iv\iv-window.exe"
Copy-Item app\uninstall.ps1 "$folder\iv"
# Blood's programs need it, and a new Windows doesn't have it. Microsoft allows programs to bring it along.
$studio = & "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -property installationPath
Copy-Item (Resolve-Path "$studio\VC\Redist\MSVC\*\x64\Microsoft.VC*.CRT\vcruntime140.dll" | Select-Object -Last 1) "$folder\iv"

# The licences of iv, and of what is inside the program.
Copy-Item LICENSE "$folder\iv\licences\iv.txt"
Copy-Item iv\themes\LICENSES.md "$folder\iv\licences\themes.md"
$toolchain = "$env:LOCALAPPDATA\Programs\Blood"
Copy-Item "$toolchain\LICENSE" "$folder\iv\licences\blood.txt"
Copy-Item "$toolchain\THIRD-PARTY-NOTICES.md" "$folder\iv\licences\blood-third-party.md"
foreach ($licence in Get-ChildItem parser\vendor\*\LICENSE*) {
    Copy-Item $licence "$folder\iv\licences\$($licence.Directory.Name)-$($licence.Name).txt"
}

$version = (& "$folder\iv\iv.exe" --version) -replace "^iv "
$archive = "iv-$version-windows-x86_64.zip"
Compress-Archive "$folder\iv\*" "$folder\$archive"
Copy-Item install.ps1 $folder
$checksum = (Get-FileHash "$folder\$archive").Hash.ToLower()
[IO.File]::WriteAllText("$PWD\$folder\checksums.txt", "$checksum  $archive`n")
"$checksum  $archive"
