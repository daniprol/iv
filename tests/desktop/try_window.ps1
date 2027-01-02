# Edits a file in the window of iv on Windows, with the keys that somebody would press.
#
#     powershell -File tests/desktop/try_window.ps1 target\iv-window.exe [picture.png]
#
# Takes the keyboard for half a minute, so don't type meanwhile. With a second argument, keeps a picture of the screen there.
param([Parameter(Mandatory)][string]$Program, [string]$Picture = "")
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -Name Screen -Namespace Iv -MemberDefinition '
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr window);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern bool PostMessageW(IntPtr window, uint message, IntPtr first, IntPtr second);
    // What the Explorer sends when somebody drops a file at a place in the window: a place, and then the path.
    public static void Drop(IntPtr window, string path, int x, int y) {
        var bytes = new System.IO.MemoryStream();
        var writer = new System.IO.BinaryWriter(bytes);
        foreach (int number in new[] { 20, x, y, 0, 1 }) writer.Write(number);
        writer.Write(System.Text.Encoding.Unicode.GetBytes(path + "\0\0"));
        IntPtr memory = Marshal.AllocHGlobal((int)bytes.Length);
        Marshal.Copy(bytes.ToArray(), 0, memory, (int)bytes.Length);
        PostMessageW(window, 0x233, memory, IntPtr.Zero);
    }'
[void][Iv.Screen]::SetProcessDPIAware()

$Program = (Resolve-Path $Program).Path
$folder = Join-Path ([IO.Path]::GetTempPath()) "iv-window-$PID"
[void](New-Item -ItemType Directory $folder)
$env:XDG_CONFIG_HOME = "$folder\config"
$env:LOCALAPPDATA = "$folder\state"
$file = "$folder\notes.txt"
[IO.File]::WriteAllText($file, "world`n")
[IO.File]::WriteAllText("$folder\one file.txt", "one`n")
[void](New-Item -ItemType Directory "$folder\config\iv")
[IO.File]::WriteAllText("$folder\config\iv\init.lua", '
iv.command("Later", function()
  iv.run({ "powershell", "-NoProfile", "-Command", "while (!(Test-Path away.txt)) { Start-Sleep -Milliseconds 100 }" })
  iv.notify("The build is done.", { title = "make", on_click = function() iv.cmd("write clicked.txt") end })
end)
')

# Waits up to 20 seconds until the block answers true.
function Wait-Until([string]$what, [scriptblock]$isTrue) {
    foreach ($i in 1..80) { if (& $isTrue) { return }; Start-Sleep -Milliseconds 250 }
    Save-Picture
    throw "This didn't happen: $what. The file has: $([IO.File]::ReadAllText($file))"
}
function Save-Picture {
    if (!$Picture) { return }
    $size = [Windows.Forms.Screen]::PrimaryScreen.Bounds
    $image = New-Object Drawing.Bitmap $size.Width, $size.Height
    [Drawing.Graphics]::FromImage($image).CopyFromScreen(0, 0, 0, 0, $image.Size)
    $image.Save([IO.Path]::GetFullPath([IO.Path]::Combine((Get-Location).Path, $Picture)))
}
# `^` is Ctrl and `+` is Shift.
function Press([string]$keys) { [Windows.Forms.SendKeys]::SendWait($keys); Start-Sleep -Milliseconds 300 }
function Has-Text([string]$text) { [IO.File]::ReadAllText($file) -eq $text }

$editor = Start-Process $Program -ArgumentList "`"$file`"" -WorkingDirectory $folder -PassThru
try {
    Wait-Until "the window opens" { $editor.Refresh(); $editor.MainWindowHandle -ne 0 }
    [void][Iv.Screen]::SetForegroundWindow($editor.MainWindowHandle)
    Start-Sleep 1
    "The window is called '$($editor.MainWindowTitle)'. It is in front: $([Iv.Screen]::GetForegroundWindow() -eq $editor.MainWindowHandle)"
    Press "ihello "
    Press "^+s"
    Wait-Until "the file has what was typed" { Has-Text "hello world`n" }
    # Everything twice, by copying and pasting. Then back, and forward again.
    Press "^+a"
    Press "^+c"
    Wait-Until "the text is in the clipboard" { ([Windows.Forms.Clipboard]::GetText() -replace "`r") -eq "hello world`n" }
    Press "GA{ENTER}"
    Press "^+v"
    Press "^+s"
    Wait-Until "the file has the text twice" { Has-Text "hello world`nhello world`n`n" }
    Press "^+z"
    Press "^+s"
    Wait-Until "the paste is undone" { Has-Text "hello world`n" }
    Press "{ESC}"

    [Iv.Screen]::Drop($editor.MainWindowHandle, "$folder\one file.txt", 100, 100)
    Wait-Until "a dropped file opens" { $editor.Refresh(); $editor.MainWindowTitle -match "one file.txt" }
    # Somebody goes to another window, and comes back with a click on the notification. Nobody can click on it from here, so iv only gets
    # the message that Windows sends then.
    Press ":Later{ENTER}"
    $other = Start-Process charmap -PassThru
    Wait-Until "the other window is in front" { [Iv.Screen]::GetForegroundWindow() -ne $editor.MainWindowHandle }
    Start-Sleep 1
    [void](New-Item "$folder\away.txt")
    Start-Sleep 3
    Save-Picture
    [void][Iv.Screen]::PostMessageW($editor.MainWindowHandle, 0x8064, [IntPtr]1, [IntPtr]0x405)
    Wait-Until "a click on the notification does what belongs to it" { Test-Path "$folder\clicked.txt" }
    $other.Kill()
    [void][Iv.Screen]::SetForegroundWindow($editor.MainWindowHandle)
    Press ":q{ENTER}"
    Wait-Until "the window closes" { $editor.HasExited }
    "iv in a window works here."
} finally {
    if (!$editor.HasExited) { $editor.Kill(); $editor.WaitForExit() }
    Remove-Item -Recurse -Force $folder
}
