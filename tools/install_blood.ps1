# Installs the version of Blood that workspace.blood asks for, in %LOCALAPPDATA%\Programs\Blood. For Windows; elsewhere, tools/install_blood.sh.
$ErrorActionPreference = "Stop"
$workspace = Get-Content -Raw (Join-Path $PSScriptRoot "..\workspace.blood")
if ($workspace -notmatch 'toolchain: "(.+?)"') { throw "workspace.blood doesn't say which version of Blood iv needs." }
$version = $Matches[1]
$installer = Join-Path ([System.IO.Path]::GetTempPath()) "install-blood-$version.ps1"
Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/anomalyco/blood/v$version/tools/install/install.ps1" -OutFile $installer
try { & $installer -Version $version } finally { Remove-Item $installer }
