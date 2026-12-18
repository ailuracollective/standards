#Requires -Version 5.1
<#
.SYNOPSIS
Install the shared ailuracollective standard into a repository without GitHub Actions.

.DESCRIPTION
The copy itself is scripts/adopt.py, the same one the sync workflow calls; this wrapper
only resolves the standards source and the Python interpreter. Without a local checkout
it downloads the standards archive at -Ref.

.PARAMETER Target
Repository to copy into. Defaults to the current directory.

.PARAMETER Ref
Standards revision to download. Defaults to main.

.PARAMETER Source
Local standards checkout, used instead of downloading.

.PARAMETER Check
Report drift and exit 1 on missing files or a differing managed file; never writes.

.PARAMETER Write
Apply the copies. This is the default when no other option is given.

.PARAMETER OptIn
Include an opt-in artifact (repeatable), for example skill-pr-writing or standard-sync-workflow.

.PARAMETER ApplyReconciled
With -Write, overwrite reconciled files that differ.

.PARAMETER Diff
Show a diff for differing files.

.EXAMPLE
./scripts/install.ps1 -Target C:\src\my-repo -Check

.EXAMPLE
./scripts/install.ps1 -Target ..\my-repo -Write -OptIn ci-workflow
#>
[CmdletBinding()]
param(
  [string]$Target = ".",
  [string]$Ref = "main",
  [string]$Source,
  [switch]$Check,
  [switch]$Write,
  [string[]]$OptIn,
  [switch]$ApplyReconciled,
  [switch]$Diff
)

$ErrorActionPreference = "Stop"
$Repository = "ailuracollective/standards"
$Temp = $null

function Get-PythonCandidate {
  $candidates = @()
  if ($env:PYTHON) { $candidates += @{ Exe = $env:PYTHON; Args = @() } }
  $candidates += @{ Exe = "python"; Args = @() }
  $candidates += @{ Exe = "python3"; Args = @() }
  $candidates += @{ Exe = "py"; Args = @("-3") }

  foreach ($candidate in $candidates) {
    if (-not (Get-Command $candidate.Exe -ErrorAction SilentlyContinue)) { continue }
    $all = @($candidate.Args) + @(
      "-c",
      "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)"
    )
    & $candidate.Exe @all 2>$null
    if ($LASTEXITCODE -eq 0) { return $candidate }
  }
  throw "Python 3.11+ is required; install it or set PYTHON."
}

function Invoke-Adopt {
  param($Python, [string[]]$Arguments)
  $all = @($Python.Args) + $Arguments
  & $Python.Exe @all
}

$adoptArgs = @()
if ($Check) { $adoptArgs += "--check" }
if ($Write) { $adoptArgs += "--write" }
if ($OptIn) { foreach ($name in $OptIn) { $adoptArgs += @("--opt-in", $name) } }
if ($ApplyReconciled) { $adoptArgs += "--apply-reconciled" }
if ($Diff) { $adoptArgs += "--diff" }
if ($adoptArgs.Count -eq 0) { $adoptArgs += "--write" }

$code = 0
try {
  if (-not $Source) {
    $sourceRoot = $null
    if ($PSScriptRoot) {
      $scriptsDir = Split-Path $PSScriptRoot -Parent
      $sourceRoot = Split-Path $scriptsDir -Parent
    }
    $localAdopt = if ($sourceRoot) { Join-Path $sourceRoot "scripts/adopt.py" } else { "" }
    $localManifest = if ($sourceRoot) {
      Join-Path $sourceRoot ".ailura/standards/adoption.toml"
    } else { "" }
    if ($sourceRoot -and (Test-Path $localAdopt) -and (Test-Path $localManifest)) {
      $Source = $sourceRoot
    } else {
      $Temp = Join-Path ([System.IO.Path]::GetTempPath()) (
        "standards-" + [guid]::NewGuid().ToString("N")
      )
      New-Item -ItemType Directory -Path $Temp | Out-Null
      $archive = Join-Path $Temp "standards.zip"
      Write-Host "Downloading $Repository@$Ref..."
      Invoke-WebRequest `
        -Uri "https://github.com/$Repository/archive/$Ref.zip" `
        -OutFile $archive `
        -UseBasicParsing
      Expand-Archive -Path $archive -DestinationPath $Temp -Force
      $Source = (Get-ChildItem -Path $Temp -Directory | Select-Object -First 1).FullName
    }
  }

  $adoptScript = Join-Path $Source "scripts/adopt.py"
  if (-not (Test-Path $adoptScript)) {
    throw "$Source is not a standards checkout (scripts/adopt.py missing)"
  }

  $python = Get-PythonCandidate
  Invoke-Adopt -Python $python -Arguments (@($adoptScript, $Target) + $adoptArgs)
  $code = $LASTEXITCODE
} finally {
  if ($Temp) { Remove-Item -Path $Temp -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $code
