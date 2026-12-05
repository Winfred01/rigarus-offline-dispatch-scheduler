param(
    [Parameter(Mandatory = $true)][string]$Executable,
    [Parameter(Mandatory = $true)][string]$SyntheticRoot,
    [Parameter(Mandatory = $true)][string]$ExpectedCommit,
    [Parameter(Mandatory = $true)][string]$ExpectedSha256
)
$ErrorActionPreference = 'Stop'
# Narrow diagnostic continuation, not a migration permit or full qualifier PASS.
$probeExe = (Resolve-Path -LiteralPath $Executable).Path
$probeRoot = (Resolve-Path -LiteralPath $SyntheticRoot).Path
if ((Get-FileHash -LiteralPath $probeExe -Algorithm SHA256).Hash -ine $ExpectedSha256) { throw 'Executable mismatch.' }
$identity = (& $probeExe identity | ConvertFrom-Json)
if ($LASTEXITCODE -ne 0 -or $identity.source_commit -cne $ExpectedCommit -or
    $identity.migration_allowed -ne $false -or $identity.preparation_allowed -ne $false) { throw 'Build/gate mismatch.' }
function Read-ProbeJson([string]$Name) {
    $path = Join-Path $probeRoot $Name
    if ((Get-Item -LiteralPath $path).Length -gt 65536) { throw 'Oversize evidence.' }
    Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
}
$marker = Read-ProbeJson 'c2a-owner.json'
$original = Read-ProbeJson 'qualification.json'
$first = Read-ProbeJson 'result-a-first.json'
$peer = Read-ProbeJson 'result-a-contender.json'
if ($marker.format -cne 'rigarus-c2a-fresh-v1' -or $original.source_commit -cne $ExpectedCommit -or
    $original.state -cne 'FAIL' -or $original.migration_allowed -ne $false -or $original.preparation_allowed -ne $false -or
    $first.state -cne 'PASS' -or $first.profile -cne $marker.profile_a -or $first.exit_kind -ne 0 -or
    $first.browser_handle_signalled -ne $true -or $peer.state -cne 'ControllerRejected' -or
    $peer.hresult -cne '0x8000FFFF' -or $peer.profile -cne $marker.profile_a) { throw 'Not this bounded failed synthetic fixture.' }
$protected = @{}
foreach ($name in @('c2a-owner.json', 'qualification.json', 'result-a-first.json', 'result-a-contender.json')) {
    $protected[$name] = (Get-FileHash -LiteralPath (Join-Path $probeRoot $name) -Algorithm SHA256).Hash
}
foreach ($phase in @('a-reopen', 'b-first', 'b-reopen')) {
    foreach ($prefix in @('ready-', 'result-', 'close-', 'independent-stdout-', 'independent-stderr-')) {
        if (Test-Path -LiteralPath (Join-Path $probeRoot ($prefix + $phase + '.json'))) { throw 'Old phase evidence must not be reused.' }
    }
}
$owned = @()
function Start-ProbePhase([string]$Phase) {
    $probeArguments = @('child', ('"' + $probeRoot + '"'), $marker.session, $Phase)
    $process = Start-Process -FilePath $probeExe -ArgumentList $probeArguments -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $probeRoot ('independent-stdout-' + $Phase + '.json')) `
        -RedirectStandardError (Join-Path $probeRoot ('independent-stderr-' + $Phase + '.json'))
    $null = $process.Handle
    $script:owned += [pscustomobject]@{ Phase = $Phase; Process = $process }
    $deadline = [DateTime]::UtcNow.AddSeconds(90)
    $ready = Join-Path $probeRoot ('ready-' + $Phase + '.json')
    $lastReadError = ''
    while ([DateTime]::UtcNow -lt $deadline) {
        if (Test-Path -LiteralPath $ready) {
            try { $value = Read-ProbeJson ('ready-' + $Phase + '.json'); return [pscustomobject]@{ Process = $process; Ready = $value; Phase = $Phase } } catch { $lastReadError = $_.Exception.Message }
        }
        if ($process.HasExited) { throw ('Native phase exited before ready: ' + $Phase + ', exit ' + $process.ExitCode) }
        Start-Sleep -Milliseconds 10
    }
    throw ('Native ready deadline: ' + $Phase + '; last read: ' + $lastReadError)
}
function Close-ProbePhase([string]$Phase) {
    $path = Join-Path $probeRoot ('close-' + $Phase + '.json')
    if (-not (Test-Path -LiteralPath $path)) {
        $stream = [System.IO.File]::Open($path, [System.IO.FileMode]::CreateNew, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
        try {
            $bytes = [Text.Encoding]::UTF8.GetBytes((@{ close = $Phase } | ConvertTo-Json -Compress))
            $stream.Write($bytes, 0, $bytes.Length)
            $stream.Flush($true)
        } finally { $stream.Dispose() }
    }
}
function Finish-ProbePhase($Run) {
    Close-ProbePhase $Run.Phase
    if (-not $Run.Process.WaitForExit(90000)) { throw ('Owned child did not exit: ' + $Run.Phase) }
    $row = Read-ProbeJson ('result-' + $Run.Phase + '.json')
    if ($Run.Process.ExitCode -ne 0 -or $row.state -cne 'PASS' -or $row.phase -cne $Run.Phase -or
        $row.exit_kind -ne 0 -or $row.exit_sender_match -ne $true -or $row.browser_handle_signalled -ne $true -or
        $row.injected_environment_match -ne $true -or $row.native_profile.exact_default_path -ne $true) { throw ('Native result rejected: ' + $Run.Phase) }
    [pscustomobject]@{ phase = $Run.Phase; worker_exit = $Run.Process.ExitCode; result = $row }
}
try {
    $a = Start-ProbePhase 'a-reopen'
    $b = Start-ProbePhase 'b-first'
    if ($a.Process.HasExited -or $a.Ready.pid -eq $b.Ready.pid -or $a.Ready.profile -cne $marker.profile_a -or
        $b.Ready.profile -cne $marker.profile_b) { throw 'Concurrent owner/profile evidence failed.' }
    $bResult = Finish-ProbePhase $b
    $aResult = Finish-ProbePhase $a
    $bAgain = Start-ProbePhase 'b-reopen'
    $bReopened = Finish-ProbePhase $bAgain
    foreach ($name in $protected.Keys) {
        if ((Get-FileHash -LiteralPath (Join-Path $probeRoot $name) -Algorithm SHA256).Hash -cne $protected[$name]) { throw 'Original failure evidence changed.' }
    }
    [ordered]@{
        state = 'IndependentCasesPassed_OverallQualificationFailed'
        source_commit = $ExpectedCommit
        original_qualifier = 'FAIL'
        same_store_cause = 'NeedsReview'
        migration_allowed = $false
        preparation_allowed = $false
        verified_quiescent = $false
        original_evidence_unchanged = $true
        concurrent_browser_pids = @($a.Ready.pid, $b.Ready.pid)
        results = @($aResult, $bResult, $bReopened)
    } | ConvertTo-Json -Depth 12
} finally {
    foreach ($entry in $owned) {
        if (-not $entry.Process.HasExited) {
            Close-ProbePhase $entry.Phase
            if (-not $entry.Process.WaitForExit(90000)) { Write-Warning ('Owned process remains: ' + $entry.Process.Id) }
        }
    }
}
