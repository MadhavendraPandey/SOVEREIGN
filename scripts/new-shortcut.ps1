[CmdletBinding()]
param(
    [ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$')]
    [string]$Name = 'showcase'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$runtime = Join-Path $root '.runtime'
if (-not (Test-Path -LiteralPath (Join-Path $root '.venv/Scripts/python.exe') -PathType Leaf)) {
    throw 'Run scripts\setup.ps1 first.'
}
if (-not (Test-Path -LiteralPath (Join-Path $runtime "demo/$Name/demo.json") -PathType Leaf)) {
    throw "Initialize the named synthetic demo before creating its shortcut."
}
$launcher = Join-Path $PSScriptRoot 'sovereign.ps1'
$location = Join-Path $runtime "SOVEREIGN-$Name.lnk"
$powershell = Join-Path ([Environment]::GetFolderPath('System')) 'WindowsPowerShell/v1.0/powershell.exe'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($location)
$shortcut.TargetPath = $powershell
$shortcut.Arguments = "-NoLogo -NoProfile -File `"$launcher`" start -Name $Name -OpenBrowser"
$shortcut.WorkingDirectory = $root
$shortcut.Description = "Launch the SOVEREIGN $Name synthetic demo."
$shortcut.IconLocation = "$(Join-Path $root 'sovereign/static/sovereign.ico'),0"
$shortcut.Save()
Write-Output $location
