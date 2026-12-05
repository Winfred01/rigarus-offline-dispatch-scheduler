param(
    [switch]$SelfTest,
    [string]$Executable,
    [string]$OriginalRoot,
    [string]$NewControlRoot
)
$ErrorActionPreference = 'Stop'
$expectedCommit = '4343c5c8bf8a19f64e1ab8909a67eca8cf8e33dc'
$expectedHash = '9126a57413c00e4ac97d3a0c0f248aff627744b65c2153d81fcf236e43164b0e'

function Get-ControlVerdict($Occupied, $Released, $Other) {
    $positive = {
        param($Row)
        $Row.worker_exit -eq 2 -and $Row.result.state -ceq 'UnexpectedControllerSuccess'
    }
    if (-not (& $positive $Released) -or -not (& $positive $Other)) {
        return [ordered]@{ a04 = 'INCONCLUSIVE'; classification = 'PeerPositiveControlNotEstablished'; full_c2a = 'NOT READY' }
    }
    if ($Occupied.worker_exit -eq 0 -and
        $Occupied.result.state -cin @('EnvironmentRejected', 'ControllerRejected') -and
        $Occupied.result.hresult -ceq '0x8007139F') {
        # The old peer's Ok(None) also has this success state. Do not manufacture
        # non-null controller proof from it, even with the expected denial.
        if ($Released.controller_non_null_verified -cne $true -or $Other.controller_non_null_verified -cne $true) {
            return [ordered]@{ a04 = 'INCONCLUSIVE'; classification = 'PositiveControllerIdentityNotObserved'; full_c2a = 'NOT READY' }
        }
        return [ordered]@{ a04 = 'PASS'; classification = 'StrictOccupiedDenialWithPositiveControls'; full_c2a = 'IndependentReviewRequired' }
    }
    return [ordered]@{ a04 = 'FAIL'; classification = 'OccupiedResultOutsideStrictContract'; full_c2a = 'NOT READY' }
}

if ($SelfTest) {
    $ok = @{ worker_exit = 2; result = @{ state = 'UnexpectedControllerSuccess' }; controller_non_null_verified = $true }
    $statusOnly = @{ worker_exit = 2; result = $ok.result }
    $denied = @{ worker_exit = 0; result = @{ state = 'ControllerRejected'; hresult = '0x8007139F' } }
    $generic = @{ worker_exit = 0; result = @{ state = 'ControllerRejected'; hresult = '0x8000FFFF' } }
    $missing = @{ worker_exit = 2; result = @{ state = 'FAIL' } }
    $checks = @(
        ((Get-ControlVerdict $denied $ok $ok).a04 -ceq 'PASS'),
        ((Get-ControlVerdict $generic $ok $ok).a04 -ceq 'FAIL'),
        ((Get-ControlVerdict $generic $generic $generic).a04 -ceq 'INCONCLUSIVE'),
        ((Get-ControlVerdict $denied $missing $ok).a04 -ceq 'INCONCLUSIVE'),
        ((Get-ControlVerdict $denied $ok $missing).a04 -ceq 'INCONCLUSIVE'),
        ((Get-ControlVerdict $ok $ok $ok).a04 -ceq 'FAIL'),
        ((Get-ControlVerdict @{ worker_exit = 2; result = $denied.result } $ok $ok).a04 -ceq 'FAIL'),
        ((Get-ControlVerdict $denied @{ worker_exit = 0; result = $ok.result } $ok).a04 -ceq 'INCONCLUSIVE'),
        ((Get-ControlVerdict $denied $statusOnly $statusOnly).a04 -ceq 'INCONCLUSIVE')
    )
    if ($checks -contains $false) { throw 'Peer classification regression failed.' }
    Write-Output ('PASS: ' + $checks.Count + ' peer-control classification cases; no WebView executed.')
    return
}

function Assert-PlainPath([string]$Path) {
    $itemPath = [IO.Path]::GetFullPath($Path)
    while ($itemPath) {
        if (Test-Path -LiteralPath $itemPath) {
            if ((Get-Item -LiteralPath $itemPath -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
                throw 'Reparse paths are not allowed.'
            }
        }
        $itemPath = [IO.Path]::GetDirectoryName($itemPath)
    }
}
function Write-NewJson([string]$Path, $Value) {
    $bytes = [Text.Encoding]::UTF8.GetBytes(($Value | ConvertTo-Json -Depth 20))
    $stream = [IO.File]::Open($Path, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
    try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
}
function Read-SmallJson([string]$Path) {
    Assert-PlainPath $Path
    if ((Get-Item -LiteralPath $Path).Length -gt 65536) { throw 'Evidence size limit.' }
    Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json
}
function Get-OriginalHashes {
    $hashes = [ordered]@{}
    foreach ($name in @('c2a-owner.json', 'qualification.json', 'result-a-first.json', 'result-a-contender.json')) {
        $path = Join-Path $original $name
        Assert-PlainPath $path
        $hashes[$name] = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    $hashes
}
foreach ($argument in @($Executable, $OriginalRoot, $NewControlRoot)) {
    if ([string]::IsNullOrWhiteSpace($argument)) { throw 'Explicit executable, original fixture and fresh control root required.' }
    Assert-PlainPath $argument
}
$exe = (Resolve-Path -LiteralPath $Executable).Path
$original = (Resolve-Path -LiteralPath $OriginalRoot).Path
$control = [IO.Path]::GetFullPath($NewControlRoot)
if ((Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash -ine $expectedHash) { throw 'Not the original tested executable.' }
$identity = & $exe identity | ConvertFrom-Json
if ($LASTEXITCODE -ne 0 -or $identity.source_commit -cne $expectedCommit -or
    $identity.migration_allowed -cne $false -or $identity.preparation_allowed -cne $false) { throw 'Source/gates mismatch.' }
$old = Read-SmallJson (Join-Path $original 'qualification.json')
$oldOwner = Read-SmallJson (Join-Path $original 'c2a-owner.json')
if ($old.state -cne 'FAIL' -or $old.source_commit -cne $expectedCommit -or
    $oldOwner.format -cne 'rigarus-c2a-fresh-v1' -or $old.migration_allowed -cne $false -or
    $old.preparation_allowed -cne $false -or $old.verified_quiescent -cne $false) { throw 'Original failure identity mismatch.' }
$before = Get-OriginalHashes
if (Test-Path -LiteralPath $control) { throw 'Control root must not exist.' }
New-Item -ItemType Directory -Path $control -ErrorAction Stop | Out-Null
New-Item -ItemType Directory -Path (Join-Path $control 'evidence') -ErrorAction Stop | Out-Null
Write-NewJson (Join-Path $control 'control-owner.json') @{
    format = 'rigarus-c2a-peer-controls-v1'; source_commit = $expectedCommit
    exe_sha256 = $expectedHash; migration_allowed = $false; preparation_allowed = $false; verified_quiescent = $false
}
Write-NewJson (Join-Path $control 'original-hashes-before.json') $before

# Read-only, out-of-process window observation. No hooks, injection or input.
Add-Type -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Text;
public static class C2APeerWindows {
    public delegate bool EnumProc(IntPtr hwnd, IntPtr data);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc proc, IntPtr data);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hwnd, out uint process);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr hwnd, StringBuilder text, int length);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr hwnd, StringBuilder text, int length);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hwnd);
    public static string[] Snapshot(int process) {
        var rows = new List<string>();
        EnumProc callback = (hwnd, unused) => {
            uint actual; uint thread = GetWindowThreadProcessId(hwnd, out actual);
            if (actual == (uint)process) {
                var cls = new StringBuilder(256); var title = new StringBuilder(256);
                GetClassName(hwnd, cls, cls.Capacity); GetWindowText(hwnd, title, title.Capacity);
                rows.Add(hwnd.ToInt64().ToString("X") + "|" + thread + "|" + actual + "|" + cls + "|" + title + "|" + IsWindowVisible(hwnd));
            }
            return true;
        };
        EnumWindows(callback, IntPtr.Zero); GC.KeepAlive(callback); return rows.ToArray();
    }
}
'@
function New-Pair([string]$Name) {
    $root = Join-Path $control $Name
    New-Item -ItemType Directory -Path $root -ErrorAction Stop | Out-Null
    $marker = [ordered]@{
        format = 'rigarus-c2a-fresh-v1'; session = [Guid]::NewGuid().ToString('N')
        profile_a = [Guid]::NewGuid().ToString('N'); profile_b = [Guid]::NewGuid().ToString('N')
    }
    Write-NewJson (Join-Path $root 'c2a-owner.json') $marker
    foreach ($slot in @('a', 'b')) { New-Item -ItemType Directory -Path (Join-Path $root ($slot + '/webview')) -ErrorAction Stop | Out-Null }
    [pscustomobject]@{ Root = $root; Marker = $marker }
}
$owned = [Collections.Generic.List[object]]::new()
function Start-Native($Pair, [string]$Phase, [string]$Case) {
    $caseDir = Join-Path $control ('evidence/' + $Case)
    New-Item -ItemType Directory -Path $caseDir -ErrorAction Stop | Out-Null
    $process = Start-Process -FilePath $exe -ArgumentList @('child', ('"' + $Pair.Root + '"'), $Pair.Marker.session, $Phase) `
        -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $caseDir 'stdout.log') -RedirectStandardError (Join-Path $caseDir 'stderr.log')
    $null = $process.Handle
    $run = [pscustomobject]@{
        Process = $process; Pair = $Pair; Phase = $Phase; Case = $Case; Directory = $caseDir
        Started = [DateTime]::UtcNow; Windows = [Collections.Generic.HashSet[string]]::new()
    }
    $owned.Add($run)
    $run
}
function Sample-Native($Run) {
    if (-not $Run.Process.HasExited) {
        foreach ($row in [C2APeerWindows]::Snapshot($Run.Process.Id)) { $null = $Run.Windows.Add($row) }
    }
}
function Wait-Ready($Run) {
    $deadline = [DateTime]::UtcNow.AddSeconds(90)
    $readyPath = Join-Path $Run.Pair.Root ('ready-' + $Run.Phase + '.json')
    while ([DateTime]::UtcNow -lt $deadline) {
        Sample-Native $Run
        if (Test-Path -LiteralPath $readyPath) {
            try { return Read-SmallJson $readyPath } catch { $lastReadError = $_.Exception.Message }
        }
        if ($Run.Process.HasExited) { throw ('Owner exited before ready: ' + $Run.Process.ExitCode) }
        Start-Sleep -Milliseconds 10
    }
    throw ('Owner ready deadline: ' + $lastReadError)
}
function Finish-Native($Run) {
    $deadline = [DateTime]::UtcNow.AddSeconds(90)
    while (-not $Run.Process.HasExited -and [DateTime]::UtcNow -lt $deadline) {
        Sample-Native $Run
        Start-Sleep -Milliseconds 10
    }
    if (-not $Run.Process.HasExited) { throw ('Owned native child deadline; retained process ' + $Run.Process.Id) }
    $Run.Process.WaitForExit()
    $ended = [DateTime]::UtcNow
    $path = Join-Path $Run.Pair.Root ('result-' + $Run.Phase + '.json')
    $value = Read-SmallJson $path
    if ($value.phase -cne $Run.Phase -or $value.profile -cne $Run.Pair.Marker.profile_a) {
        throw 'Raw result phase/profile mismatch; original evidence retained.'
    }
    $archive = Join-Path $Run.Directory 'result.json'
    $resultHash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
    # No overwrite: preserve the bytes in this case before reusing the fixed phase.
    [IO.File]::Move($path, $archive)
    if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -cne $resultHash) { throw 'Result archive changed.' }
    $row = [ordered]@{
        case = $Run.Case; phase = $Run.Phase; worker_pid = $Run.Process.Id; worker_exit = $Run.Process.ExitCode
        started_utc = $Run.Started.ToString('o'); ended_utc = $ended.ToString('o')
        elapsed_ms = ($ended - $Run.Started).TotalMilliseconds; observed_windows = @($Run.Windows)
        requested_udf_canonical = (Resolve-Path -LiteralPath (Join-Path $Run.Pair.Root 'a/webview')).Path
        result = $value; result_sha256 = $resultHash.ToLowerInvariant()
        com = 'STA initialization required in exact source; success HRESULT not exposed by original binary'
        environment_options = 'Exact original default options with ExclusiveUserDataFolderAccess=true; source reviewed'
        controller_error_substage = 'Original binary merges call-return and callback error; NOT OBSERVED independently'
        peer_browser_pid = $null; peer_exit_callback = 'Not registered by original peer; NOT OBSERVED'
        controller_non_null_verified = $false
        migration_allowed = $false; preparation_allowed = $false; verified_quiescent = $false
    }
    Write-NewJson (Join-Path $Run.Directory 'observation.json') $row
    $row
}
function Close-Owner($Run) {
    $path = Join-Path $Run.Pair.Root ('close-' + $Run.Phase + '.json')
    if (-not (Test-Path -LiteralPath $path)) { Write-NewJson $path @{ close = $Run.Phase } }
}
try {
    $pair = New-Pair 'reference'
    $other = New-Pair 'other'
    $owner = Start-Native $pair 'a-first' 'owner'
    $ready = Wait-Ready $owner
    if ($ready.profile -cne $pair.Marker.profile_a -or $ready.source -cne 'http://tauri.localhost/') { throw 'Reference owner identity mismatch.' }
    Write-NewJson (Join-Path $control 'owner-ready.json') $ready
    $occupied = Finish-Native (Start-Native $pair 'a-contender' 'occupied')
    if ($owner.Process.HasExited) { throw 'A owner not alive after occupied control.' }
    $otherResult = Finish-Native (Start-Native $other 'a-contender' 'other-free')
    if ($owner.Process.HasExited) { throw 'A owner not alive during different-UDF control.' }
    Close-Owner $owner
    $ownerResult = Finish-Native $owner
    if ($ownerResult.worker_exit -ne 0 -or $ownerResult.result.state -cne 'PASS' -or
        $ownerResult.result.exit_kind -ne 0 -or $ownerResult.result.exit_sender_match -cne $true -or
        $ownerResult.result.browser_handle_signalled -cne $true) { throw 'Reference owner did not normally release its browser.' }
    $released = Finish-Native (Start-Native $pair 'a-contender' 'released-a')
    $after = Get-OriginalHashes
    if (($before | ConvertTo-Json -Compress) -cne ($after | ConvertTo-Json -Compress)) { throw 'Original FAIL evidence changed.' }
    Write-NewJson (Join-Path $control 'original-hashes-after.json') $after
    $summary = [ordered]@{
        source_commit = $expectedCommit; exe_sha256 = $expectedHash
        verdict = Get-ControlVerdict $occupied $released $otherResult
        occupied = $occupied; other_free = $otherResult; owner_release = $ownerResult; released_a = $released
        original_fail_unchanged = $true; owned_worker_residuals = @($owned | Where-Object { -not $_.Process.HasExited }).Count
        migration_allowed = $false; preparation_allowed = $false; verified_quiescent = $false
    }
    Write-NewJson (Join-Path $control 'summary.json') $summary
    $summary | ConvertTo-Json -Depth 20
} finally {
    foreach ($run in $owned) {
        if (-not $run.Process.HasExited -and $run.Phase -cne 'a-contender') { Close-Owner $run }
        if (-not $run.Process.WaitForExit(90000)) { Write-Warning ('Owned child retained after deadline: ' + $run.Process.Id) }
    }
}
