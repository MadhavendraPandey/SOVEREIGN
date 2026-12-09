[CmdletBinding()]
param(
    [switch]$Offline,
    [string]$Wheelhouse = 'wheelhouse',
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Push-Location -LiteralPath $root
try {
    $versionCheck = 'import platform, sys; sys.exit(0 if sys.version_info[:3] == (3, 13, 14) and sys.implementation.name == ''cpython'' and platform.machine() == ''AMD64'' else ''CPython 3.13.14 x64 is required.'')'
    $venvPython = Join-Path $root '.venv/Scripts/python.exe'
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        & $Python -c $versionCheck
        if ($LASTEXITCODE -ne 0) { throw 'Install CPython 3.13.14 x64 or supply its executable with -Python.' }
        & $Python -m venv (Join-Path $root '.venv')
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
            throw 'Virtual environment creation failed.'
        }
    }
    & $venvPython -c $versionCheck
    if ($LASTEXITCODE -ne 0) { throw 'The existing virtual environment uses a different interpreter.' }
    $offlineArgs = @()
    if ($Offline) {
        $offlineArgs = @('--no-index', '--find-links', (Resolve-Path -LiteralPath $Wheelhouse).Path)
    }
    & $venvPython -m pip --isolated --disable-pip-version-check install @offlineArgs --require-hashes --only-binary=:all: -r docs/architecture/windows-cp313.lock
    if ($LASTEXITCODE -ne 0) { throw 'Installation from the pinned wheel lock failed.' }
    & $venvPython -m pip --isolated --disable-pip-version-check check
    if ($LASTEXITCODE -ne 0) { throw 'Installed dependency check failed.' }
    if (-not (Test-Path -LiteralPath .runtime)) {
        New-Item -ItemType Directory -Path .runtime | Out-Null
        $owner = [System.Security.Principal.WindowsIdentity]::GetCurrent().User.Value
        icacls .runtime /grant:r "*${owner}:(OI)(CI)(F)" '*S-1-5-18:(OI)(CI)(F)' '*S-1-5-32-544:(OI)(CI)(F)' | Out-Null
        if ($LASTEXITCODE -ne 0) { throw 'Runtime ownership grants failed. Review the ACL before proceeding.' }
        icacls .runtime /inheritance:r | Out-Null
        if ($LASTEXITCODE -ne 0) { throw 'Runtime inheritance change failed. Review the ACL before proceeding.' }
    }
    Write-Output 'Installation complete. Use scripts\sovereign.ps1 init to create a synthetic demonstration.'
}
finally {
    Pop-Location
}
