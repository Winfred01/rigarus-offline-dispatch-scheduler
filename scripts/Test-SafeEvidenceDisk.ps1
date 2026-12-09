param([switch]$ExecuteDisk, [string]$EvidenceRoot)
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
if (-not $ExecuteDisk) { throw 'EXPLICIT_SYNTHETIC_DISK_TEST_REQUIRED' }
if ([string]::IsNullOrWhiteSpace($EvidenceRoot)) { throw 'NEW_OWNED_EVIDENCE_ROOT_REQUIRED' }
$modulePath = Join-Path $PSScriptRoot 'SafeEvidence.ps1'
if ((Get-FileHash -LiteralPath $modulePath -Algorithm SHA256).Hash.ToLowerInvariant() -cne '057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb') { throw 'REVIEWED_MODULE_CHANGED' }
. $modulePath
Import-Module CimCmdlets -ErrorAction Stop # Type metadata only, never a provider.
$root = [IO.Path]::GetFullPath($EvidenceRoot)
if (Test-Path -LiteralPath $root) { throw 'EVIDENCE_ROOT_ALREADY_EXISTS' }
$ancestor = Split-Path $root -Parent
if (-not (Test-Path -LiteralPath $ancestor -PathType Container)) { throw 'EVIDENCE_PARENT_MISSING' }
while ($ancestor) {
    $item = Get-Item -LiteralPath $ancestor -Force
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'REPARSE_ANCESTOR' }
    $ancestor = Split-Path $ancestor -Parent
}
$null = New-Item -ItemType Directory -Path $root -ErrorAction Stop # No Force: exclusive fresh root.
$clock = [Diagnostics.Stopwatch]::StartNew()
$cases = [Collections.Generic.List[object]]::new()
$script:forbiddenCalls = 0
function Get-CimInstance { $script:forbiddenCalls++; throw 'REAL_QUERY_FORBIDDEN' }
function Start-Process { $script:forbiddenCalls++; throw 'CHILD_FORBIDDEN' }
function Assert-Disk { param([bool]$Condition, [string]$Reason); if (-not $Condition) { throw $Reason } }
function New-DiskCase {
    param([string]$Name)
    if ($clock.Elapsed.TotalSeconds -gt 15) { throw 'DISK_SUITE_BUDGET' }
    $path = Join-Path $root $Name
    $null = New-Item -ItemType Directory -Path $path -ErrorAction Stop
    return $path
}
function Hash-DiskBytes {
    param([byte[]]$Bytes)
    return [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($Bytes)).ToLowerInvariant()
}
function Get-DiskFiles {
    param([string]$Directory)
    $result = @()
    foreach ($file in Get-ChildItem -LiteralPath $Directory -File) {
        $result += [pscustomobject]@{ Name = $file.Name; Bytes = $file.Length; SHA256 = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant() }
    }
    return $result
}
function New-DiskWriter {
    param([string]$Directory)
    $expected = [ordered]@{}
    $attempts = [Collections.Generic.List[string]]::new()
    $failures = [Collections.Generic.List[object]]::new()
    $writeImplementation = ${function:Write-CimEvidenceNew}
    $writer = {
        param($Name, $Text)
        $attempts.Add($Name)
        try {
            & $writeImplementation -Directory $Directory -Name $Name -Text $Text
            # Only record success AFTER the real writer's sync/close/readback returns.
            $expected[$Name] = [Text.UTF8Encoding]::new($false, $true).GetBytes($Text)
        } catch {
            $exception = $_.Exception
            if ($null -ne $exception.InnerException) { $exception = $exception.InnerException }
            $failures.Add([pscustomobject]@{ Name = $Name; Type = $exception.GetType().FullName; HResult = ('0x{0:X8}' -f ($exception.HResult -band 0xffffffffL)) })
            throw
        }
    }.GetNewClosure()
    return [pscustomobject]@{ Write = $writer; Expected = $expected; Attempts = $attempts; Failures = $failures }
}
function New-DiskRecord {
    $exception = [Microsoft.Management.Infrastructure.CimException]::new('Synthetic disk capture error')
    $exception.Data[2] = 'integer key'
    $exception.Data['2'] = 'string key'
    $exception.Data[$true] = @('synthetic array', @{ Nested = 'synthetic' })
    return [Management.Automation.ErrorRecord]::new($exception, 'Synthetic.Disk.Error', [Management.Automation.ErrorCategory]::WriteError, $null)
}
function Save-DiskRecord {
    param($Writer, $Json, $CliXml)
    $parameters = @{ Record = (New-DiskRecord); Context = @{ HostName = 'SyntheticHost'; PSVersion = 'SyntheticVersion'; Administrator = $false; NativeToken = @{ Elevation = [pscustomobject]@{ Observed = $true; Value = 0 } } }; FailureStage = 'SyntheticDiskStage'; WriteNew = $Writer.Write }
    if ($null -ne $Json) { $parameters.Json = $Json }
    if ($null -ne $CliXml) { $parameters.CliXml = $CliXml }
    return Save-CimErrorEvidence @parameters
}
function Confirm-DiskWriter {
    param([string]$Directory, $Writer)
    foreach ($name in $Writer.Expected.Keys) {
        $path = Join-Path $Directory $name
        # Independent exclusive open proves no writer FileShare.None handle is retained.
        $stream = [IO.File]::Open($path, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
        try { Assert-Disk ($stream.Length -eq $Writer.Expected[$name].Length) 'ACTUAL_LENGTH_MISMATCH' } finally { $stream.Dispose() }
        $back = [IO.File]::ReadAllBytes($path)
        Assert-Disk ([Linq.Enumerable]::SequenceEqual[byte]($back, $Writer.Expected[$name])) 'INDEPENDENT_BYTE_MISMATCH'
        $null = [Text.UTF8Encoding]::new($false, $true).GetString($back)
        Assert-Disk ((Hash-DiskBytes $back) -ceq (Hash-DiskBytes $Writer.Expected[$name])) 'INDEPENDENT_HASH_MISMATCH'
    }
}
function Add-DiskCase {
    param([string]$Id, [string]$State, [string]$Directory, $Writer, $Capture)
    Confirm-DiskWriter $Directory $Writer
    if ($null -ne $Capture) {
        Assert-Disk ($Capture.OriginalFailureStage -ceq 'SyntheticDiskStage') 'FIRST_FAILURE_CHANGED'
        Assert-Disk (-not $Capture.AuthorizationGranted) 'AUTHORITY_CREATED'
    }
    $cases.Add([pscustomobject]@{ Id = $Id; Test = 'PASS'; CaptureState = $State; WriteAttempts = $Writer.Attempts.Count; FilesIndependentlyVerified = $Writer.Expected.Count; WriterFailures = $Writer.Failures.ToArray(); Files = @(Get-DiskFiles $Directory) })
}
$failure = $null
$writer = $null
$stage = 'D01'
try {
    $directory = New-DiskCase 'D01-complete'
    $writer = New-DiskWriter $directory
    $capture = Save-DiskRecord $writer
    Assert-Disk ($capture.Persistence -ceq 'SavedWithinPolicy' -and $writer.Expected.Count -eq 7) 'COMPLETE_CAPTURE_FAILED'
    $critical = [IO.File]::ReadAllText((Join-Path $directory 'minimum.json'), [Text.UTF8Encoding]::new($false, $true)) | ConvertFrom-Json
    Assert-Disk ($critical.ExceptionType -ceq 'Microsoft.Management.Infrastructure.CimException') 'CRITICAL_EXCEPTION_TYPE'
    Assert-Disk ($critical.FullyQualifiedErrorId -ceq 'Synthetic.Disk.Error') 'CRITICAL_FQID'
    Assert-Disk ($critical.Category -ceq 'WriteError') 'CRITICAL_CATEGORY'
    Assert-Disk ($critical.HResultHex -match '^0x[0-9A-F]{8}$') 'CRITICAL_HRESULT'
    $context = [IO.File]::ReadAllText((Join-Path $directory 'context.json'), [Text.UTF8Encoding]::new($false, $true)) | ConvertFrom-Json
    Assert-Disk ($context.PowerShellVersion -ceq 'SyntheticVersion' -and $context.IsAdministrator -ceq $false) 'CONTEXT_FIELDS'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D02'
    $directory = New-DiskCase 'D02-existing-file'
    Write-CimEvidenceNew $directory 'minimum.txt' 'PREEXISTING_SYNTHETIC_EVIDENCE'
    $originalHash = (Get-FileHash -LiteralPath (Join-Path $directory 'minimum.txt') -Algorithm SHA256).Hash
    $writer = New-DiskWriter $directory; $capture = Save-DiskRecord $writer
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 6 -and $writer.Failures.Count -eq 1) 'COLLISION_NOT_REJECTED'
    Assert-Disk ((Get-FileHash -LiteralPath (Join-Path $directory 'minimum.txt') -Algorithm SHA256).Hash -ceq $originalHash) 'COLLISION_OVERWROTE_ORIGINAL'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D03'
    $directory = New-DiskCase 'D03-details-write-denied'
    $null = New-Item -ItemType Directory -Path (Join-Path $directory 'details.json') -ErrorAction Stop
    $writer = New-DiskWriter $directory; $capture = Save-DiskRecord $writer
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 6 -and $writer.Failures.Count -eq 1) 'DIRECTORY_COLLISION_NOT_REJECTED'
    Assert-Disk (Test-Path -LiteralPath (Join-Path $directory 'details.json') -PathType Container) 'CONFLICT_DIRECTORY_CHANGED'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D04'
    $directory = New-DiskCase 'D04-json-unavailable'
    $writer = New-DiskWriter $directory
    $capture = Save-DiskRecord $writer -Json { throw 'Synthetic JSON serializer failure' }
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 4 -and $capture.SaveErrors.Count -eq 3) 'JSON_FAILURE_MISREPORTED'
    Assert-Disk ((Test-Path -LiteralPath (Join-Path $directory 'minimum.txt')) -and (Test-Path -LiteralPath (Join-Path $directory 'context.txt'))) 'INDEPENDENT_MINIMUM_LOST'
    Assert-Disk (-not (Test-Path -LiteralPath (Join-Path $directory 'details.json'))) 'FAILED_JSON_WRITTEN'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D05'
    $directory = New-DiskCase 'D05-clixml-unavailable'
    $writer = New-DiskWriter $directory
    $capture = Save-DiskRecord $writer -CliXml { throw 'Synthetic CLI XML serializer failure' }
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 6) 'XML_FAILURE_MISREPORTED'
    Assert-Disk (-not (Test-Path -LiteralPath (Join-Path $directory 'details.clixml'))) 'FAILED_XML_WRITTEN'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D06'
    $directory = New-DiskCase 'D06-missing-destination'
    $missing = Join-Path $directory 'absent'
    $writer = New-DiskWriter $missing; $capture = Save-DiskRecord $writer
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 0 -and $writer.Failures.Count -eq 7 -and $capture.SaveErrors.Count -eq 7) 'MISSING_DIRECTORY_MISREPORTED'
    Assert-Disk (-not (Test-Path -LiteralPath $missing)) 'DESTINATION_AUTOCREATED'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D07'
    $directory = New-DiskCase 'D07-status-write-denied'
    $null = New-Item -ItemType Directory -Path (Join-Path $directory 'save-status.txt') -ErrorAction Stop
    $writer = New-DiskWriter $directory; $capture = Save-DiskRecord $writer
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 6) 'STATUS_FAILURE_REPORTED_COMPLETE'
    Assert-Disk ($capture.Artifacts['save-status.txt'] -ceq 'Failed') 'STATUS_FAILURE_NOT_RETAINED'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture

    $stage = 'D08'
    $directory = New-DiskCase 'D08-exact-limit'
    $writer = New-DiskWriter $directory
    & $writer.Write 'minimum.txt' ('x' * 65536)
    $rejected = $false
    try { & $writer.Write 'context.txt' ('x' * 65537) } catch { $rejected = $true }
    Assert-Disk ($rejected -and $writer.Expected.Count -eq 1) 'BYTE_LIMIT_NOT_ENFORCED'
    Assert-Disk (-not (Test-Path -LiteralPath (Join-Path $directory 'context.txt'))) 'OVERSIZE_FILE_CREATED'
    Add-DiskCase $stage 'LimitRejectionObserved' $directory $writer $null

    $stage = 'D09'
    $directory = New-DiskCase 'D09-strict-utf8'
    $writer = New-DiskWriter $directory
    & $writer.Write 'minimum.txt' "Synthetic 中文`n"
    $rejected = $false
    try { & $writer.Write 'context.txt' ([string][char]0xd800) } catch { $rejected = $true }
    Assert-Disk ($rejected -and $writer.Expected.Count -eq 1) 'INVALID_UTF8_NOT_REJECTED'
    Assert-Disk (-not (Test-Path -LiteralPath (Join-Path $directory 'context.txt'))) 'INVALID_UTF8_FILE_CREATED'
    Add-DiskCase $stage 'UTF8RejectionObserved' $directory $writer $null

    $stage = 'D10'
    $directory = New-DiskCase 'D10-minimum-write-denied'
    $null = New-Item -ItemType Directory -Path (Join-Path $directory 'minimum.txt') -ErrorAction Stop
    $writer = New-DiskWriter $directory; $capture = Save-DiskRecord $writer
    Assert-Disk ($capture.Persistence -ceq 'Incomplete' -and $writer.Expected.Count -eq 6) 'MINIMUM_WRITE_FAILURE_MISREPORTED'
    Assert-Disk (Test-Path -LiteralPath (Join-Path $directory 'minimum.json') -PathType Leaf) 'INDEPENDENT_JSON_LOST'
    Add-DiskCase $stage $capture.Persistence $directory $writer $capture
    Assert-Disk ($script:forbiddenCalls -eq 0) 'FORBIDDEN_CALL_OBSERVED'
} catch {
    $failure = [pscustomobject]@{ Stage = $stage; Type = $_.Exception.GetType().FullName; Reason = (Protect-CimEvidenceText $_.Exception.Message) }
    $cases.Add([pscustomobject]@{ Id = $stage; Test = 'FAIL'; CaptureState = 'Unproven'; WriterFailures = $(if ($null -ne $writer) { $writer.Failures.ToArray() } else { @() }) })
}
$summary = [ordered]@{
    Format = 'rigarus-synthetic-disk-evidence-v1'; Status = $(if ($null -eq $failure) { 'PASS' } else { 'FAIL' })
    Qualification = 'SyntheticDiskOnly_NotCIM_NotConstruct_NotPowerLoss'
    PowerShellVersion = $PSVersionTable.PSVersion.ToString(); OSBuild = [Environment]::OSVersion.Version.Build
    ElapsedSeconds = $clock.Elapsed.TotalSeconds; ModuleSHA256 = (Get-FileHash -LiteralPath $modulePath -Algorithm SHA256).Hash.ToLowerInvariant()
    DiskTestSHA256 = (Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
    Cases = $cases.ToArray(); Failure = $failure; RealCimQueries = $script:forbiddenCalls
    Worker = 0; ChildExperiments = 0; Guard = 0; Request = 0; Lab = 0; SQLite = 0; Backup = 0; DDL = 0; Construct = 0
    migration_allowed = $false; preparation_allowed = $false; verified_quiescent = $false
}
# Save the test receipt independently; if it fails, report failure to the caller.
$text = ConvertTo-Json -InputObject $summary -Depth 12
$bytes = [Text.UTF8Encoding]::new($false, $true).GetBytes($text)
$receipt = Join-Path $root 'disk-summary.json'
$stream = [IO.File]::Open($receipt, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
Assert-Disk ([Linq.Enumerable]::SequenceEqual[byte]($bytes, [IO.File]::ReadAllBytes($receipt))) 'SUMMARY_READBACK_FAILED'
[pscustomobject]@{ Status = $summary.Status; Cases = $cases.Count; PASS = @($cases | Where-Object Test -eq PASS).Count; FAIL = @($cases | Where-Object Test -eq FAIL).Count; SummarySHA256 = (Get-FileHash -LiteralPath $receipt -Algorithm SHA256).Hash.ToLowerInvariant(); Failure = $failure; RealCIM = $script:forbiddenCalls } | ConvertTo-Json -Depth 5
if ($null -ne $failure) { exit 1 }
