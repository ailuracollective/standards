#Requires -Version 5.1
<#
.SYNOPSIS
Install the shared ailuracollective standard into a repository without GitHub Actions.

.DESCRIPTION
The copy itself is the cli.adoption CLI, the same one the sync workflow calls; this wrapper
only resolves the standards source and the Python interpreter. Without a local checkout
it downloads the standards archive at -Ref.

Uses uv when available; otherwise it installs pydantic and cyclopts with pip
if the chosen Python lacks them.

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
Include one or more opt-in artifacts as a comma-separated list, for example
-OptIn skill-pr-writing,standard-sync-workflow.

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
$Deps = $null
$previousPythonPath = $env:PYTHONPATH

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
    $exitCode = 1
    try {
      & $candidate.Exe @all 2>$null
      $exitCode = $LASTEXITCODE
    } catch {
      # $PSNativeCommandUseErrorActionPreference can promote a nonzero exit to
      # a terminating error; try the next candidate instead of stopping.
      continue
    }
    if ($exitCode -eq 0) { return $candidate }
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
    $localAdopt = if ($PSScriptRoot) {
      Join-Path (Split-Path $PSScriptRoot -Parent) "cli/adoption/cli.py"
    } else { "" }
    $localManifest = if ($PSScriptRoot) {
      Join-Path (Split-Path $PSScriptRoot -Parent) ".ailura/standards/adoption.toml"
    } else { "" }
    if ($localAdopt -and (Test-Path $localAdopt) -and (Test-Path $localManifest)) {
      $Source = Split-Path $PSScriptRoot -Parent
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

  $adoptModule = Join-Path $Source "cli/adoption/cli.py"
  if (-not (Test-Path $adoptModule)) {
    throw "$Source is not a standards checkout (cli/adoption/cli.py missing)"
  }

  # The package lives at the standards checkout root; run it as a module.
  $env:PYTHONPATH = $Source
  if (Get-Command uv -ErrorAction SilentlyContinue) {
    # --no-project keeps the checkout's own .venv untouched; the versions match
    # the `scripts` group in pyproject.toml.
    & uv run --no-project --with "pydantic==2.13.5" --with "cyclopts==5.8.0" `
      python -m cli.adoption.cli $Target @adoptArgs
  } else {
    $python = Get-PythonCandidate
    $probe = @($python.Args) + @("-c", "import pydantic, cyclopts")
    & $python.Exe @probe 2>$null
    if ($LASTEXITCODE -ne 0) {
      $Deps = Join-Path ([System.IO.Path]::GetTempPath()) (
        "adopt-deps-" + [guid]::NewGuid().ToString("N")
      )
      Write-Host "Installing pydantic and cyclopts..."
      $pipArgs = @($python.Args) + @(
        "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
        "--target", $Deps, "pydantic==2.13.5", "cyclopts==5.8.0"
      )
      & $python.Exe @pipArgs
      if ($LASTEXITCODE -ne 0) {
        throw "Could not install pydantic and cyclopts; install them yourself or install uv."
      }
      $env:PYTHONPATH = "$Deps$([System.IO.Path]::PathSeparator)$Source"
    }
    Invoke-Adopt -Python $python -Arguments (@("-m", "cli.adoption.cli", $Target) + $adoptArgs)
  }
  $code = $LASTEXITCODE
} finally {
  if ($null -eq $previousPythonPath) {
    Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
  } else {
    $env:PYTHONPATH = $previousPythonPath
  }
  if ($Deps) { Remove-Item -Path $Deps -Recurse -Force -ErrorAction SilentlyContinue }
  if ($Temp) { Remove-Item -Path $Temp -Recurse -Force -ErrorAction SilentlyContinue }
}
exit $code
