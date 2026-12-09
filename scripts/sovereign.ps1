[CmdletBinding()]
param(
    [Parameter(Mandatory, Position=0)]
    [ValidateSet('init','reset','status','start','stop','doctor','open','check-model')]
    [string]$Action,
    [string]$Name = 'showcase',
    [ValidateSet('both','industrial','workshop')]
    [string]$Environment = 'both',
    [ValidateSet('quick','standard','capacity')]
    [string]$Size = 'standard',
    [switch]$OpenBrowser
)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Split-Path $PSScriptRoot -Parent)
try {
    $python = '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw 'Run scripts\setup.ps1 first.' }
    $commandArgs = @($Action, '--name', $Name, '--environment', $Environment, '--size', $Size)
    if ($OpenBrowser) { $commandArgs += '--open-browser' }
    & $python -m sovereign.launcher @commandArgs
    exit $LASTEXITCODE
}
finally {
    Pop-Location
}
