# Deletes iv, which lives in the folder of this script. `iv uninstall` runs it after asking. install.ps1 has put it here.
$ErrorActionPreference = "Stop"
$folder = $PSScriptRoot

Remove-Item "$([Environment]::GetFolderPath('Programs'))\iv.lnk" -ErrorAction SilentlyContinue
Remove-Item "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\iv" -ErrorAction SilentlyContinue

# Read and written as it is, since parts such as %USERPROFILE% have to stay.
$variables = [Microsoft.Win32.Registry]::CurrentUser.CreateSubKey("Environment")
$path = [string]$variables.GetValue("Path", "", "DoNotExpandEnvironmentNames")
if (($path -split ";") -contains $folder) {
    $variables.SetValue("Path", ($path -split ";" | Where-Object { $_ -and $_ -ne $folder }) -join ";", "ExpandString")
}
$variables.Close()

# Windows doesn't delete a program that runs, as iv does now. But it can move to the folder for temporary files.
foreach ($program in Get-ChildItem $folder -File | Where-Object { $_.Extension -in ".exe", ".dll", ".old" }) {
    Move-Item $program.FullName (Join-Path ([IO.Path]::GetTempPath()) "iv-deleted-$([Guid]::NewGuid().ToString('N'))")
}
Remove-Item -Recurse -Force $folder
