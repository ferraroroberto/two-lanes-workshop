#Requires -Version 5.1
<#
.SYNOPSIS
    The gate for two-lanes-workshop: one command, one verdict.

.DESCRIPTION
    Runs every stage even after one fails, so a single run shows everything that is
    red: fleet_ratchets.run_ratchets (each ratchet enabled in .fleet.toml, rules in
    docs/<name>-ratchet.md, then pytest), the starter's own tests, the deck freshness
    check, the vault check (docs/facilitator-guide.md) and ruff.

    Every stage ends in [PASS] or [FAIL]. Exit 3 means "not confirmed" (a tool is
    missing, git is unusable, a file cannot be read) and fails the gate.

    Run from anywhere:  & .\scripts\verify-before-ship.ps1

    The last line on stdout is `GATE-RESULT: PASS` or `GATE-RESULT: FAIL`, on every
    path that can still run code. Never pipe the gate when its exit code matters (a
    pipeline reports its last command's status); assert on that line instead.
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"

# gate-verdict:begin
$script:StageFailures = @()

function Write-GateResult($verdict) {
    Write-Host "GATE-RESULT: $verdict"
}

# The exit code is the first real failure's. It is 3 only when every failed stage
# was "not confirmed", so a red stage is never reported as merely unconfirmed.
function Complete-Gate([int]$Code = 0) {
    if ($script:StageFailures.Count -gt 0) {
        Write-Host ""
        Write-Host "Failed stages:" -ForegroundColor Red
        foreach ($failure in $script:StageFailures) {
            Write-Host ("  {0} (exit {1})" -f $failure.Name, $failure.Code) -ForegroundColor Red
        }
        if ($Code -eq 0) {
            $real = @($script:StageFailures | Where-Object { $_.Code -ne 3 })
            $Code = if ($real.Count -gt 0) { $real[0].Code } else { 3 }
        }
    }
    Write-GateResult $(if ($Code -eq 0) { "PASS" } else { "FAIL" })
    exit $Code
}

trap {
    Write-Host ""
    Write-Host "[FAIL] the gate aborted on an unhandled error:" -ForegroundColor Red
    Write-Host ("       {0}" -f $_.Exception.Message) -ForegroundColor Red
    Complete-Gate 1
}

function Invoke-Stage {
    param([string]$Name, [scriptblock]$Body)
    Write-Host "==> $Name" -ForegroundColor Cyan
    $global:LASTEXITCODE = $null
    try {
        & $Body
        # No exit code means nothing ran to completion: not confirmed, never a pass.
        $code = if ($null -eq $global:LASTEXITCODE) { 3 } else { $global:LASTEXITCODE }
    } catch {
        Write-Host ("       {0}" -f $_.Exception.Message) -ForegroundColor Red
        $code = 1
    }
    if ($code -eq 0) {
        Write-Host "[PASS] $Name" -ForegroundColor Green
        return
    }
    if ($code -eq 3) {
        Write-Host "[FAIL] ${Name}: NOT CONFIRMED (exit 3) - counts as a failure" -ForegroundColor Red
    } else {
        Write-Host "[FAIL] $Name failed (exit $code)" -ForegroundColor Red
    }
    $script:StageFailures += [pscustomobject]@{ Name = $Name; Code = $code }
}
# gate-verdict:end

Set-Location (Join-Path $PSScriptRoot "..")

$py = ".\.venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Write-Host "[FAIL] .venv not found at $py" -ForegroundColor Red
    Write-Host "       Create it:  python -m venv .venv" -ForegroundColor Red
    Write-Host "       Then:       $py -m pip install -r requirements.txt" -ForegroundColor Red
    Complete-Gate 1
}

# The runner runs every enabled ratchet, carries on after a failure, and brackets
# pytest with the runtime write probe so a file the tests leave under a code folder fails.
$pyAbs = (Resolve-Path $py).Path
$env:PYTHONDONTWRITEBYTECODE = "1"
Invoke-Stage "ratchets and tests" { & $pyAbs -m fleet_ratchets.run_ratchets --tests $pyAbs -m pytest -q tests }
# A separate run: data/starter/ ships with its own pytest.ini, as the workshop lanes receive it.
Invoke-Stage "starter tests" { & $pyAbs -m pytest -q -p no:cacheprovider data/starter/tests }
# Rebuilds the decks in memory: a step edited without them is a stale slide in the room.
Invoke-Stage "deck" { & $pyAbs -m scripts.build_deck --check }
# Opens every zip and scores every sealed checkpoint; without the passwords it is "not confirmed".
Invoke-Stage "vault" { & $pyAbs -m scripts.build_vault --check }
Invoke-Stage "ruff" { & $pyAbs -m ruff check . }
Remove-Item Env:PYTHONDONTWRITEBYTECODE

Complete-Gate 0
