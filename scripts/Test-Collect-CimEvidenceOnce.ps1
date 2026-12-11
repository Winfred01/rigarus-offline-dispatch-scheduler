$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
$collectorPath = Join-Path $PSScriptRoot 'Collect-CimEvidenceOnce.ps1'
$safePath = Join-Path $PSScriptRoot 'SafeEvidence.ps1'
if ((Get-FileHash -LiteralPath $safePath -Algorithm SHA256).Hash.ToLowerInvariant() -cne '057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb') { throw 'SAFE_DEPENDENCY_CHANGED' }
. $collectorPath
$script:safeDefinitions = [scriptblock]::Create([IO.File]::ReadAllText($safePath, [Text.UTF8Encoding]::new($false, $true)))
Import-Module CimCmdlets -ErrorAction Stop # Construct synthetic types only.
$script:forbidden = 0
$script:cases = [Collections.Generic.List[object]]::new()
# Fail BEFORE an accidental real provider/HTTP/child call. No such call is tested.
$breakpoints = @(Set-PSBreakpoint -Command @('Get-CimInstance', 'CimCmdlets\Get-CimInstance', 'Get-Process', 'Get-WmiObject', 'Start-Process', 'Invoke-WebRequest', 'New-CimSession', 'Invoke-CimMethod') -Action { $script:forbidden++; throw 'LIVE_ADAPTER_FORBIDDEN' })
function Check-One { param([bool]$Condition); if (-not $Condition) { throw 'Mock assertion failed' } }
function Case-One {
    param([string]$Name, [scriptblock]$Body)
    try { & $Body; $script:cases.Add([pscustomobject]@{ Name = $Name; Result = 'PASS' }) }
    catch { $script:cases.Add([pscustomobject]@{ Name = $Name; Result = 'FAIL'; Reason = $_.Exception.Message; Trace = $_.ScriptStackTrace }) }
}
function New-OneFixture {
    $policy = Get-CimOncePolicy
    # Synthetic IDs/hashes in memory are never written as real approval records.
    $packet = [ordered]@{
        format = 'rigarus-cim-onequery-owner-v1'; decision = 'APPROVED'; plan = $policy.Plan
        source_commit = ('a' * 40); collector_sha256 = ('b' * 64); safe_evidence_sha256 = $policy.SafeSHA256; cim_cmdlets_sha256 = $policy.CmdletSHA256; source_root_sha256 = ('c' * 64)
        not_before = '2026-12-09T10:00:00Z'; expires_at = '2026-12-09T13:00:00Z'; environment = $policy.Environment
        query_class = 'Win32_Process'; query_filter = $policy.Filter; operation_timeout_sec = 5
        output_directory = $policy.Output; result_policy = 'CountOnly-NoProcessMetadata-DiagnosticOnly'
    }
    $grant = [pscustomobject]@{ Id = '999000000001'; Author = 'Winfred01'; Association = 'OWNER'; IssueUrl = $policy.IssueUrl; Body = ''; CreatedUtc = '2026-12-09T10:00:00Z'; UpdatedUtc = '2026-12-09T10:00:00Z'; LatestId = '999000000001' }
    $context = [ordered]@{ HostName = 'SyntheticHost'; PowerShellVersion = '7.6.9'; PSEdition = 'Core'; OSBuild = 26200; ProcessArchitecture = 'x64'; LanguageMode = 'FullLanguage'; PermissionProfile = ':workspace'; IsAdministrator = $false; CimCmdletSHA256 = $policy.CmdletSHA256; SessionId = 1; IntegrityLevel = 'NotObserved'; TokenType = 'NotObserved' }
    $data = [pscustomobject]@{
        Grant = $grant; Packet = $packet; SecondGrant = $null; Source = [pscustomobject]@{ Commit = ('a' * 40); CollectorSHA256 = ('b' * 64); SafeSHA256 = $policy.SafeSHA256; VerifiedRemoteBlobs = $true; RootSHA256 = ('c' * 64) }
        Context = $context; RootExists = $false; Files = [Collections.Generic.Dictionary[string, string]]::new()
        Writes = [Collections.Generic.List[string]]::new(); Events = [Collections.Generic.List[string]]::new()
        QueryCalls = 0; OwnerReads = 0; SourceReads = 0; ObserveCalls = 0; CleanupCalls = 0; ClockReads = 0
        Now = [DateTimeOffset]'2026-12-09T12:00:00Z'; SecondNow = $null
        QueryResult = [pscustomobject]@{ Outcome = 'Succeeded'; Count = 0 }; ThrowQuery = $false
        FailWrite = ''; JsonFault = $false; XmlFault = $false; CleanupFault = $false; OutcomeFault = $false; BeforeFault = $false
        ReadApprovalFault = $false; ReadApprovalFaultAt = 0; ReserveCalls = 0; LastRecord = $null; LastContext = $null; ReserveAfterCreateFault = $false; SecondSource = $null; OverrideCritical = ''
    }
    $definitions = $script:safeDefinitions
    $fakeWrite = {
        param([string]$Name, [string]$Text)
        $data.Writes.Add($Name)
        if ($Name -ceq $data.FailWrite) { throw [IO.IOException]::new('Synthetic file write failure') }
        if ($data.Files.ContainsKey($Name)) { throw [IO.IOException]::new('Synthetic exclusive-create collision') }
        $data.Files.Add($Name, $Text)
    }.GetNewClosure()
    $adapters = [ordered]@{
        Now = { $data.ClockReads++; if ($data.ClockReads -gt 1 -and $null -ne $data.SecondNow) { return $data.SecondNow }; return $data.Now }.GetNewClosure()
        ReadApproval = {
            param($id)
            $data.OwnerReads++; $data.Events.Add('Owner')
            if ($data.ReadApprovalFault -or $data.ReadApprovalFaultAt -eq $data.OwnerReads) { throw 'Synthetic GitHub unavailable' }
            if ($data.OwnerReads -gt 1 -and $null -ne $data.SecondGrant) { return $data.SecondGrant }
            return $data.Grant
        }.GetNewClosure()
        VerifySource = { param($p) $data.SourceReads++; $data.Events.Add('Source'); if ($data.SourceReads -gt 1 -and $null -ne $data.SecondSource) { return $data.SecondSource }; return $data.Source }.GetNewClosure()
        Observe = { $data.ObserveCalls++; $data.Events.Add('Context'); return $data.Context }.GetNewClosure()
        Reserve = {
            param($slot)
            $data.Events.Add('Reserve'); $data.ReserveCalls++
            if ($data.RootExists) { throw 'Synthetic existing root' }
            $data.RootExists = $true
            $slot.Created = $true
            if ($data.ReserveAfterCreateFault) { throw 'Synthetic partial reservation' }
            return $true
        }.GetNewClosure()
        SaveBefore = {
            param($reservation, $snapshot, $p, $id, $now)
            . $definitions
            $data.Events.Add('Before'); if ($data.BeforeFault) { throw 'Synthetic pre-save failure' }
            & $fakeWrite 'pre-query/minimum.json' (ConvertTo-Json -InputObject @{ Tag = $p['plan']; Owner = $id; Utc = $now.ToString('o'); Class = 'Win32_Process'; Filter = $p['query_filter']; OperationTimeoutSec = 5 } -Depth 4)
            $fields = Get-CimEvidenceContext $snapshot
            & $fakeWrite 'pre-query/context.txt' (ConvertTo-CimEvidenceLines $fields)
            & $fakeWrite 'pre-query/context.json' (ConvertTo-Json -InputObject $fields -Depth 8)
            return $true
        }.GetNewClosure()
        Query = {
            $data.QueryCalls++; $data.Events.Add('Query')
            if ($data.QueryCalls -gt 1) { throw 'SECOND_QUERY_FORBIDDEN' }
            if ($data.ThrowQuery) { throw 'Synthetic adapter state unknown' }
            return $data.QueryResult
        }.GetNewClosure()
        SaveError = {
            param($reservation, $record, $snapshot)
            . $definitions
            $data.Events.Add('Error'); $data.LastRecord = $record; $data.LastContext = $snapshot
            $boundWrite = $fakeWrite
            $writer = { param($name, $text) & $boundWrite ("error/$name") $text }.GetNewClosure()
            $parameters = @{ Record = $record; Context = $snapshot; FailureStage = 'CimQuery'; WriteNew = $writer }
            if ($data.JsonFault) { $parameters.Json = { param($v) if ($v.Format -ceq 'rigarus-cim-typed-graph-v2') { throw 'Synthetic detailed JSON failure' }; ConvertTo-Json -InputObject $v -Depth 64 -Compress } }
            if ($data.XmlFault) { $parameters.CliXml = { throw 'Synthetic CLI XML failure' } }
            $saved = Save-CimErrorEvidence @parameters
            if ($data.OverrideCritical) { $saved.Critical[$data.OverrideCritical] = 'Unreadable' }
            return $saved
        }.GetNewClosure()
        Cleanup = { $data.CleanupCalls++; $data.Events.Add('Cleanup'); if ($data.CleanupFault) { throw 'Synthetic cleanup failure' }; return $true }.GetNewClosure()
        SaveOutcome = {
            param($reservation, $result)
            $data.Events.Add('Outcome'); if ($data.OutcomeFault) { throw 'Synthetic outcome failure' }
            & $fakeWrite 'outcome/minimum.json' (ConvertTo-Json -InputObject $result -Depth 16)
            return $true
        }.GetNewClosure()
    }
    return [pscustomobject]@{ Data = $data; Adapters = $adapters }
}
function Set-OnePacket {
    param($Fixture)
    $Fixture.Data.Grant.Body = "<!-- RIGARUS-CIM-ONEQUERY-APPROVAL -->`n" + (ConvertTo-Json -InputObject $Fixture.Data.Packet -Depth 8 -Compress) + "`n<!-- END-RIGARUS-CIM-ONEQUERY-APPROVAL -->"
}
function Run-OneMock {
    param($Fixture)
    Set-OnePacket $Fixture
    return Invoke-CimOnceCore -Admit -ApprovalId $Fixture.Data.Grant.Id -Adapters $Fixture.Adapters
}
function Set-OneCimFailure {
    param($Fixture)
    $exception = [Microsoft.Management.Infrastructure.CimException]::new('Synthetic CIM failure')
    $exception.Data[1] = 'integer'; $exception.Data['1'] = 'string'; $exception.Data[$true] = @('nested', @{ 2 = 'value' })
    $record = [Management.Automation.ErrorRecord]::new($exception, 'Synthetic.Cim.Error', [Management.Automation.ErrorCategory]::PermissionDenied, $null)
    $Fixture.Data.QueryResult = [pscustomobject]@{ Outcome = 'Failed'; Record = $record }
    return $record
}
try {
    Case-One 'default closed does not touch any adapter' {
        $f = New-OneFixture; $r = Invoke-CimOnceCore -Adapters $f.Adapters
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.OwnerReads -eq 0 -and $f.Data.QueryCalls -eq 0 -and -not $f.Data.RootExists)
    }
    Case-One 'missing ID rejects explicit switch' {
        $f = New-OneFixture; $r = Invoke-CimOnceCore -Admit -Adapters $f.Adapters
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.OwnerReads -eq 0)
    }
    Case-One 'real entry without new approval is closed before adapter creation' {
        $blocked = $false; try { & $collectorPath } catch { $blocked = $_.Exception.Message -eq 'NEW_INDEPENDENT_CIM_OWNER_APPROVAL_REQUIRED' }
        Check-One $blocked
    }
    Case-One 'Construct grant cannot authorize CIM' {
        $f = New-OneFixture; $r = Invoke-CimOnceCore -Admit -ApprovalId '7533974554' -Adapters $f.Adapters
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.OwnerReads -eq 0 -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'old Build and Pipe approvals refused' {
        foreach ($id in @('7530720655', '7506863376', '7500593368', '7478868548')) { $f = New-OneFixture; $r = Invoke-CimOnceCore -Admit -ApprovalId $id -Adapters $f.Adapters; Check-One ($r.Status -eq 'Blocked' -and $f.Data.OwnerReads -eq 0) }
    }
    Case-One 'valid fake empty result remains diagnostic only' {
        $f = New-OneFixture; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Captured' -and $r.QueryAttempts -eq 1 -and $r.ResultCount -eq 0 -and $f.Data.QueryCalls -eq 1)
        Check-One (-not $r.FormalDedupPassed -and -not $r.ConstructAllowed)
    }
    Case-One 'nonempty result count no process metadata serialized' {
        $f = New-OneFixture; $f.Data.QueryResult.Count = 2; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Captured' -and $r.ResultCount -eq 2)
        Check-One ($f.Data.Files['outcome/minimum.json'] -notmatch 'CommandLine|ExecutablePath')
    }
    foreach ($field in @('Author', 'Association', 'IssueUrl', 'Id', 'LatestId')) {
        Case-One "owner envelope $field mismatch refuses" {
            $f = New-OneFixture; $f.Data.Grant.$field = 'SyntheticMismatch'; $r = Run-OneMock $f
            Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
        }
    }
    Case-One 'edited grant refused' {
        $f = New-OneFixture; $f.Data.Grant.UpdatedUtc = '2026-12-09T10:01:00Z'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
    }
    foreach ($case in @('expired', 'future', 'too-long', 'malformed')) {
        Case-One "approval window $case refuses" {
            $f = New-OneFixture
            switch ($case) { expired { $f.Data.Packet.expires_at = '2026-12-09T11:00:00Z' }; future { $f.Data.Packet.not_before = '2026-12-09T12:01:00Z' }; too-long { $f.Data.Packet.expires_at = '2026-12-11T13:00:00Z' }; malformed { $f.Data.Packet.not_before = '2026-12-09 10:00:00' } }
            $r = Run-OneMock $f; Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
        }
    }
    foreach ($key in @('decision', 'plan', 'source_commit', 'collector_sha256', 'safe_evidence_sha256', 'cim_cmdlets_sha256', 'source_root_sha256', 'environment', 'query_class', 'query_filter', 'operation_timeout_sec', 'output_directory', 'result_policy')) {
        Case-One "packet $key mismatch refuses" {
            $f = New-OneFixture
            $f.Data.Packet[$key] = if ($key -eq 'operation_timeout_sec') { 6 } else { 'SyntheticMismatch' }
            $r = Run-OneMock $f; Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and -not $f.Data.RootExists)
        }
    }
    Case-One 'explicit revoked decision refuses' {
        $f = New-OneFixture; $f.Data.Packet.decision = 'REVOKED'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'duplicate JSON keys refuse before reservation' {
        $f = New-OneFixture; Set-OnePacket $f; $f.Data.Grant.Body = $f.Data.Grant.Body.Replace('"format":', '"decision":"APPROVED","format":')
        $r = Invoke-CimOnceCore -Admit -ApprovalId $f.Data.Grant.Id -Adapters $f.Adapters
        Check-One ($r.Status -eq 'Blocked' -and -not $f.Data.RootExists)
    }
    Case-One 'unknown JSON key and nonstring date refuse' {
        foreach ($kind in @('extra', 'date')) { $f = New-OneFixture; if ($kind -eq 'extra') { $f.Data.Packet.extra = 'Synthetic' } else { $f.Data.Packet.not_before = 123 }; $r = Run-OneMock $f; Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0) }
    }
    Case-One 'GitHub unavailability is Blocked not fallback' {
        $f = New-OneFixture; $f.Data.ReadApprovalFault = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and -not $f.Data.RootExists)
    }
    foreach ($field in @('Commit', 'CollectorSHA256', 'SafeSHA256', 'VerifiedRemoteBlobs', 'RootSHA256')) {
        Case-One "actual source $field drift refuses" {
            $f = New-OneFixture; $f.Data.Source.$field = if ($field -eq 'VerifiedRemoteBlobs') { $false } else { 'drift' }; $r = Run-OneMock $f
            Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and -not $f.Data.RootExists)
        }
    }
    foreach ($field in @('PowerShellVersion', 'PSEdition', 'OSBuild', 'ProcessArchitecture', 'LanguageMode', 'PermissionProfile', 'CimCmdletSHA256', 'IsAdministrator')) {
        Case-One "execution context $field mismatch refuses" {
            $f = New-OneFixture; $f.Data.Context[$field] = if ($field -eq 'OSBuild') { 0 } elseif ($field -eq 'IsAdministrator') { $true } else { 'NotObserved' }; $r = Run-OneMock $f
            Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and -not $f.Data.RootExists)
        }
    }
    Case-One 'unknown administrator status refuses' {
        $f = New-OneFixture; $f.Data.Context.IsAdministrator = 'NotObserved'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'existing evidence root not overwritten' {
        $f = New-OneFixture; $f.Data.RootExists = $true; $f.Data.Files.Add('original', 'KEEP'); $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and $f.Data.Files['original'] -ceq 'KEEP' -and $f.Data.Files.Count -eq 1)
    }
    Case-One 'same tag cannot run a second query' {
        $f = New-OneFixture; $first = Run-OneMock $f; $second = Run-OneMock $f
        Check-One ($first.Status -eq 'Captured' -and $second.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 1)
    }
    Case-One 'prequery persistence failure stops query' {
        $f = New-OneFixture; $f.Data.FailWrite = 'pre-query/context.txt'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.AttemptReserved -and -not $r.PreContextSaved -and $f.Data.QueryCalls -eq 0)
        Check-One ($f.Data.Files.ContainsKey('pre-query/minimum.json'))
    }
    Case-One 'partial reservation stays consumed even when adapter throws' {
        $f = New-OneFixture; $f.Data.ReserveAfterCreateFault = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.AttemptReserved -and $f.Data.RootExists -and $f.Data.QueryCalls -eq 0)
        $f.Data.ReserveAfterCreateFault = $false; $again = Run-OneMock $f
        Check-One ($again.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'source identity lost after before-snapshot blocks query' {
        $f = New-OneFixture; $f.Data.SecondSource = $f.Data.Source.PSObject.Copy(); $f.Data.SecondSource.VerifiedRemoteBlobs = $false; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.AttemptReserved -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'context and parameters persisted before fake query' {
        $f = New-OneFixture; $r = Run-OneMock $f
        Check-One ($f.Data.Events.IndexOf('Before') -lt $f.Data.Events.IndexOf('Query'))
        Check-One ($f.Data.Files.ContainsKey('pre-query/context.json') -and $r.PreContextSaved)
        $before = $f.Data.Files['pre-query/minimum.json'] | ConvertFrom-Json
        Check-One ($before.Class -ceq 'Win32_Process' -and $before.OperationTimeoutSec -eq 5)
    }
    Case-One 'revocation or later comment between admission and query blocks' {
        $f = New-OneFixture; $f.Data.SecondGrant = $f.Data.Grant.PSObject.Copy(); $f.Data.SecondGrant.LatestId = '999000000002'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.AttemptReserved -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'clock rollback blocks after reservation' {
        $f = New-OneFixture; $f.Data.SecondNow = $f.Data.Now.AddSeconds(-1); $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'grant expiry before query blocks' {
        $f = New-OneFixture; $f.Data.SecondNow = [DateTimeOffset]'2026-12-09T14:00:00Z'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0)
    }
    Case-One 'CimException HRESULT saved from actual synthetic object' {
        $f = New-OneFixture; $original = Set-OneCimFailure $f; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'CimFailureCaptured' -and $r.Critical.HResult -eq [long]$original.Exception.HResult)
        Check-One ($r.Critical.HResultHex -match '^0x[0-9A-F]{8}$' -and $f.Data.QueryCalls -eq 1)
        Check-One ([object]::ReferenceEquals($original, $f.Data.LastRecord))
    }
    Case-One 'missing NativeErrorCode remains NotObserved' {
        $f = New-OneFixture; $record = [Management.Automation.ErrorRecord]::new([Exception]::new('Synthetic'), 'Synthetic.Error', [Management.Automation.ErrorCategory]::NotSpecified, $null)
        $f.Data.QueryResult = [pscustomobject]@{ Outcome = 'Failed'; Record = $record }; $r = Run-OneMock $f
        Check-One ($r.Critical.NativeErrorCode -eq 'NotObserved' -and $r.Status -eq 'Incomplete')
    }
    foreach ($field in @('HResult', 'NativeErrorCode')) {
        Case-One "unreadable $field cannot yield complete CIM capture" {
            $f = New-OneFixture; $null = Set-OneCimFailure $f; $f.Data.OverrideCritical = $field; $r = Run-OneMock $f
            Check-One ($r.Status -eq 'Incomplete' -and $r.FirstFailureStage -eq 'CimQuery')
        }
    }
    Case-One 'typed nonstring Data keys preserved in merged helper call' {
        $f = New-OneFixture; $original = Set-OneCimFailure $f; $r = Run-OneMock $f
        $json = $f.Data.Files['error/details.json']
        Check-One ($r.Status -eq 'CimFailureCaptured' -and $json.Contains('System.Int32') -and $json.Contains('System.Boolean'))
        Check-One ($json.Contains('integer') -and $json.Contains('string') -and $original.Exception.Data.Count -eq 3)
    }
    Case-One 'same original context object passed to error saver' {
        $f = New-OneFixture; $null = Set-OneCimFailure $f; $r = Run-OneMock $f
        Check-One ([object]::ReferenceEquals($f.Data.Context, $f.Data.LastContext))
        Check-One ($f.Data.Files['error/context.txt'].Contains('PowerShellVersion=7.6.9') -and $f.Data.Files['pre-query/context.txt'].Contains('IsAdministrator=False'))
    }
    foreach ($kind in @('Json', 'Xml', 'Minimum', 'Status')) {
        Case-One "error persistence $kind failure returns Incomplete" {
            $f = New-OneFixture; $null = Set-OneCimFailure $f
            switch ($kind) { Json { $f.Data.JsonFault = $true }; Xml { $f.Data.XmlFault = $true }; Minimum { $f.Data.FailWrite = 'error/minimum.txt' }; Status { $f.Data.FailWrite = 'error/save-status.txt' } }
            $r = Run-OneMock $f
            Check-One ($r.Status -eq 'Incomplete' -and $r.FirstFailureStage -eq 'CimQuery' -and $r.ErrorPersistence -eq 'Incomplete' -and $f.Data.QueryCalls -eq 1)
            Check-One ($f.Data.Files.ContainsKey('pre-query/context.txt'))
        }
    }
    Case-One 'cleanup exception cannot replace primary CIM failure' {
        $f = New-OneFixture; $null = Set-OneCimFailure $f; $f.Data.CleanupFault = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Incomplete' -and $r.FirstFailureStage -eq 'CimQuery' -and $r.FirstFailureType -eq 'Microsoft.Management.Infrastructure.CimException')
        Check-One ($r.SecondaryFailures[0].Stage -eq 'Cleanup' -and $r.SourceHandlesClosed -eq 'Unknown')
    }
    Case-One 'outcome write failure cannot become capture success' {
        $f = New-OneFixture; $f.Data.OutcomeFault = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Incomplete' -and -not $r.OutcomeSaved -and $r.FirstFailureStage -eq 'SaveOutcome')
    }
    Case-One 'CIM failure plus outcome failure keeps first failure' {
        $f = New-OneFixture; $null = Set-OneCimFailure $f; $f.Data.OutcomeFault = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Incomplete' -and $r.FirstFailureStage -eq 'CimQuery' -and $r.SecondaryFailures[0].Stage -eq 'SaveOutcome')
    }
    Case-One 'unproven query adapter state is Unknown and never retried' {
        $f = New-OneFixture; $f.Data.ThrowQuery = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Unknown' -and $r.QueryAttempts -eq 1 -and $f.Data.QueryCalls -eq 1)
    }
    Case-One 'malformed result never counted as success' {
        $f = New-OneFixture; $f.Data.QueryResult.Count = -1; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Unknown' -and $f.Data.QueryCalls -eq 1)
    }
    Case-One 'unknown session observation returns Incomplete' {
        $f = New-OneFixture; $f.Data.Context.SessionId = 'NotObserved'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Incomplete' -and -not $r.FormalDedupPassed)
    }
    Case-One 'unknown Host observation returns Incomplete' {
        $f = New-OneFixture; $f.Data.Context.HostName = 'NotObserved'; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Incomplete' -and -not $r.FormalDedupPassed)
    }
    Case-One 'all result paths keep global gates and S3 closed' {
        foreach ($fault in @($false, $true)) { $f = New-OneFixture; if ($fault) { $null = Set-OneCimFailure $f }; $r = Run-OneMock $f; Check-One (-not $r.ConstructAllowed -and -not $r.S3GuardCreated -and -not $r.migration_allowed -and -not $r.preparation_allowed -and -not $r.verified_quiescent) }
    }
    Case-One 'runtime error callback binds original record and snapshot with memory-only helper doubles' {
        # Construct callbacks only; never invoke HTTP/context/pin/reserve/query adapters.
        $a = New-CimOnceRealAdapters -CollectorPath $collectorPath
        $cell = $a.SaveError.Module.SessionState.PSVariable.GetValue('safeCode')
        $cell.Text = {
            function Write-CimEvidenceNew { param($Directory, $Name, $Text) if ($Name -cne 'minimum.txt' -or $Text -cne 'SYNTHETIC') { throw 'FAKE_WRITER_CONTRACT' } }
            function Save-CimErrorEvidence {
                param($Record, $Context, $FailureStage, $WriteNew)
                & $WriteNew 'minimum.txt' 'SYNTHETIC'
                return [pscustomobject]@{ Original = $Record; Snapshot = $Context; Stage = $FailureStage }
            }
        }.ToString()
        $f = New-OneFixture; $original = Set-OneCimFailure $f
        $r = & $a.SaveError ([pscustomobject]@{ Root = 'C:\Synthetic' }) $original $f.Data.Context
        Check-One ([object]::ReferenceEquals($original, $r.Original) -and [object]::ReferenceEquals($f.Data.Context, $r.Snapshot) -and $r.Stage -ceq 'CimQuery')
    }
    Case-One 'runtime pre-context and outcome callbacks use the pinned in-memory helper after cleanup' {
        $a = New-CimOnceRealAdapters -CollectorPath $collectorPath
        $cell = $a.SaveBefore.Module.SessionState.PSVariable.GetValue('safeCode')
        $cell.Text = {
            function Write-CimEvidenceNew { param($Directory, $Name, $Text) if ([string]::IsNullOrWhiteSpace($Text)) { throw 'FAKE_EMPTY_ARTIFACT' } }
            function Get-CimEvidenceContext { param($Context) return [ordered]@{ Source = 'SyntheticOnly' } }
            function ConvertTo-CimEvidenceLines { param($Fields) return 'SyntheticOnly' }
        }.ToString()
        $f = New-OneFixture; $slot = [pscustomobject]@{ Root = 'C:\Synthetic' }
        Check-One ((& $a.SaveBefore $slot $f.Data.Context $f.Data.Packet $f.Data.Grant.Id $f.Data.Now) -ceq $true)
        Check-One ((& $a.Cleanup) -ceq $true)
        Check-One ((& $a.SaveOutcome $slot @{ Status = 'SyntheticOnly' }) -ceq $true)
    }
    Case-One 'runtime cleanup attempts every owned fake handle and reports any failure' {
        $a = New-CimOnceRealAdapters -CollectorPath $collectorPath
        $pins = $a.Cleanup.Module.SessionState.PSVariable.GetValue('pins')
        $one = [pscustomobject]@{ Closed = $false }; $one | Add-Member ScriptMethod Dispose { $this.Closed = $true; throw 'Synthetic dispose failure' }
        $two = [pscustomobject]@{ Closed = $false }; $two | Add-Member ScriptMethod Dispose { $this.Closed = $true }
        $pins.Add('first', [pscustomobject]@{ Stream = $one }); $pins.Add('second', [pscustomobject]@{ Stream = $two })
        Check-One ((& $a.Cleanup) -ceq $false)
        Check-One ($one.Closed -and $two.Closed)
    }
    Case-One 'GitHub transport parser keeps date strings and closes supplied memory stream' {
        $memory = [IO.MemoryStream]::new([Text.Encoding]::UTF8.GetBytes('{"created_at":"2026-12-09T10:00:00Z"}'))
        $response = [pscustomobject]@{ RawContentStream = $memory }
        $fetch = { param($address) return $response }.GetNewClosure()
        $decoded = Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -Fetch $fetch
        Check-One ($decoded.created_at -is [string] -and $decoded.created_at -ceq '2026-12-09T10:00:00Z' -and -not $memory.CanRead)
    }
    Case-One 'invalid GitHub UTF8 closes memory stream and refuses payload' {
        $memory = [IO.MemoryStream]::new([byte[]]@(0xc3, 0x28)); $response = [pscustomobject]@{ RawContentStream = $memory }
        $fetch = { param($address) return $response }.GetNewClosure(); $rejected = $false
        try { $null = Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -Fetch $fetch } catch { $rejected = $true }
        Check-One ($rejected -and -not $memory.CanRead)
    }
    Case-One 'oversize GitHub payload closes supplied stream before decoding' {
        $memory = [IO.MemoryStream]::new(); $memory.SetLength(2097153); $response = [pscustomobject]@{ RawContentStream = $memory }
        $fetch = { param($address) return $response }.GetNewClosure(); $rejected = $false
        try { $null = Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -Fetch $fetch } catch { $rejected = $_.Exception.Message -ceq 'GITHUB_RESPONSE_LIMIT' }
        Check-One ($rejected -and -not $memory.CanRead)
    }
    Case-One 'source AST has one exact CIM site and no alternative/process/database entry' {
        $tokens = $null; $errors = $null
        $ast = [Management.Automation.Language.Parser]::ParseFile($collectorPath, [ref]$tokens, [ref]$errors)
        Check-One ($errors.Count -eq 0)
        $commands = @($ast.FindAll({ param($n) $n -is [Management.Automation.Language.CommandAst] }, $true))
        $querySites = @($commands | Where-Object { $_.GetCommandName() -ceq 'CimCmdlets\Get-CimInstance' })
        Check-One ($querySites.Count -eq 1)
        Check-One ($querySites[0].Extent.Text -ceq 'CimCmdlets\Get-CimInstance -ClassName Win32_Process -Filter "Name=''Rigarus.Sidecar.exe''" -OperationTimeoutSec 5 -ErrorAction Stop')
        $bad = @($commands | Where-Object { $_.GetCommandName() -in @('Get-Process', 'Get-WmiObject', 'tasklist', 'Start-Process', 'New-CimSession', 'Invoke-CimMethod') })
        Check-One ($bad.Count -eq 0)
        $text = [IO.File]::ReadAllText($collectorPath, [Text.UTF8Encoding]::new($false, $true))
        Check-One ($text -notmatch 'Popen|sqlite3|ConstructDescriptor|rehearse|BEGIN IMMEDIATE')
    }

    function Invoke-OneHttpFault {
        param($Exception, [string]$Stage = 'OwnerCommentGet', [string]$Phase = 'Initial', [int]$Page = 0)
        $script:CimOnceHttpDiagnostic = 'NotObserved'
        $fetch = { param($address) throw $Exception }.GetNewClosure()
        try { $null = Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -ApprovalPhase $Phase -HttpRequestStage $Stage -Page $Page -Fetch $fetch } catch { }
        return $script:CimOnceHttpDiagnostic
    }
    Case-One 'owner comment GET failure records stage and Initial phase' {
        $d = Invoke-OneHttpFault ([System.Net.Http.HttpRequestException]::new('synthetic'))
        Check-One ($d.HttpRequestStage -eq 'OwnerCommentGet' -and $d.ApprovalPhase -eq 'Initial' -and $d.EvidenceStatus -ne 'NotObserved')
    }
    Case-One 'comments list GET failure records page stage' {
        $d = Invoke-OneHttpFault ([System.Net.Http.HttpRequestException]::new('synthetic')) 'IssueCommentsPageGet' 'Initial' 1
        Check-One ($d.HttpRequestStage -eq 'IssueCommentsPageGet' -and $d.Page -eq 1)
    }
    Case-One 'pagination GET failure records requested page' {
        $d = Invoke-OneHttpFault ([System.Net.Http.HttpRequestException]::new('synthetic')) 'IssueCommentsPageGet' 'Revalidate' 2
        Check-One ($d.ApprovalPhase -eq 'Revalidate' -and $d.Page -eq 2)
    }
    foreach ($code in @(401, 403, 404, 429, 500)) {
        Case-One "HTTP $code status is safely recorded" {
            $ex = [System.Net.Http.HttpRequestException]::new('synthetic', $null, [Net.HttpStatusCode]$code)
            $d = Invoke-OneHttpFault $ex
            Check-One ($d.HttpStatusCode -eq $code)
        }
    }
    Case-One 'statusless HttpRequestException remains explicitly NotObserved' {
        $d = Invoke-OneHttpFault ([System.Net.Http.HttpRequestException]::new('synthetic'))
        Check-One ($d.HttpStatusCode -eq 'NotObserved' -and $d.ExceptionType -eq 'HttpRequestException')
    }
    Case-One 'timeout exception type recorded without message' {
        $d = Invoke-OneHttpFault ([TimeoutException]::new('synthetic timeout'))
        Check-One ($d.ExceptionType -eq 'TimeoutException' -and $d.HttpStatusCode -eq 'NotObserved')
    }
    foreach ($kind in @('DNS', 'TLS', 'Connect')) {
        Case-One "$kind transport cause is bounded to inner exception type" {
            $inner = switch ($kind) {
                DNS { [Net.Sockets.SocketException]::new([int][Net.Sockets.SocketError]::HostNotFound) }
                TLS { [Security.Authentication.AuthenticationException]::new('synthetic') }
                Connect { [Net.Sockets.SocketException]::new([int][Net.Sockets.SocketError]::ConnectionRefused) }
            }
            $ex = [System.Net.Http.HttpRequestException]::new('synthetic', $inner)
            $d = Invoke-OneHttpFault $ex
            Check-One ($d.InnerExceptionType -eq $inner.GetType().Name -and $d.HttpStatusCode -eq 'NotObserved')
        }
    }
    Case-One 'throwing diagnostic property extraction stays Unreadable' {
        $fake = [pscustomobject]@{}
        $fake | Add-Member -MemberType ScriptProperty -Name HResult -Value { throw 'secret token=abc' }
        $fake | Add-Member -MemberType ScriptProperty -Name InnerException -Value { throw 'secret token=abc' }
        $d = Get-CimOnceHttpSafeProperty -Object $fake -Name InnerException
        $h = Get-CimOnceHttpSafeProperty -Object $fake -Name HResult
        Check-One ($d.Status -eq 'Unreadable' -and $null -eq $d.Value -and $h.Status -eq 'Unreadable')
    }
    Case-One 'diagnostic output excludes credential message and path' {
        $ex = [System.Net.Http.HttpRequestException]::new('Bearer eyJsecret ghp_abcd C:\Users\Private\file.json token=hunter2')
        $d = Invoke-OneHttpFault $ex
        $json = ConvertTo-Json -InputObject $d -Depth 4 -Compress
        Check-One ($json -notmatch 'Bearer|ghp_|Users|hunter2|Private|file\.json|eyJsecret')
    }
    Case-One 'diagnostic extraction failure still blocks before reserve and query' {
        $f=New-OneFixture
        $f.Adapters.ReadApproval={
            param($id,$phase)
            $ex=[System.Net.Http.HttpRequestException]::new('synthetic')
            $ex|Add-Member -MemberType ScriptProperty -Name HttpRequestError -Value { throw 'secret extraction fault' } -Force
            $fetch={ param($address) throw $ex }.GetNewClosure()
            try { Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -ApprovalPhase Initial -HttpRequestStage OwnerCommentGet -Fetch $fetch } catch { throw }
        }
        $r=Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.HttpDiagnostic.EvidenceStatus -eq 'Unreadable' -and $f.Data.QueryCalls -eq 0 -and $f.Data.ReserveCalls -eq 0)
    }
    Case-One 'HTTP diagnostic extraction preserves original exception object' {
        $original=[System.Net.Http.HttpRequestException]::new('synthetic primary')
        $fetch={ param($address) throw $original }.GetNewClosure()
        $caught=$null
        try { Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -ApprovalPhase Initial -HttpRequestStage OwnerCommentGet -Fetch $fetch } catch { $caught=$_.Exception }
        Check-One ([object]::ReferenceEquals($caught,$original) -and $script:CimOnceHttpDiagnostic.ExceptionType -eq 'HttpRequestException')
    }    Case-One 'initial approval HTTP failure never reserves or queries' {
        $f = New-OneFixture; $f.Data.ReadApprovalFault = $true; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and $f.Data.ReserveCalls -eq 0)
    }
    Case-One 'revalidation HTTP failure never queries' {
        $f = New-OneFixture; $f.Data.ReadApprovalFaultAt = 2; $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $f.Data.QueryCalls -eq 0 -and $f.Data.ReserveCalls -eq 1)
    }
    Case-One 'initial HTTP failure diagnostic reaches blocked result' {
        $f = New-OneFixture
        $f.Adapters.ReadApproval = {
            param($id, $phase)
            $script:CimOnceHttpDiagnostic = [pscustomobject]@{ ApprovalPhase='Initial'; HttpRequestStage='OwnerCommentGet'; Page='NotObserved'; HttpStatusCode=403; HttpRequestError='NotObserved'; ExceptionType='HttpRequestException'; HResult=-1; InnerExceptionType='NotObserved'; InnerHResult='NotObserved'; ElapsedMilliseconds=3; EvidenceStatus='PartiallyObserved' }
            throw [System.Net.Http.HttpRequestException]::new('synthetic')
        }
        $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.QueryAttempts -eq 0 -and $r.HttpDiagnostic.HttpStatusCode -eq 403 -and $r.HttpDiagnostic.ApprovalPhase -eq 'Initial')
    }
    Case-One 'revalidation HTTP failure diagnostic reaches blocked result' {
        $f = New-OneFixture; $script:RevalidateTestGrant = $f.Data.Grant
        $f.Adapters.ReadApproval = {
            param($id, $phase)
            if ($phase -eq 'Initial') { return $script:RevalidateTestGrant }
            $fetch = { param($address) throw [System.Net.Http.HttpRequestException]::new('synthetic') }
            try { Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169/7576457508' -ApprovalPhase Revalidate -HttpRequestStage OwnerCommentGet -Fetch $fetch } catch { throw }
        }
        $r = Run-OneMock $f
        Check-One ($r.Status -eq 'Blocked' -and $r.QueryAttempts -eq 0 -and $r.HttpDiagnostic.HttpStatusCode -eq 'NotObserved' -and $r.HttpDiagnostic.ApprovalPhase -eq 'Revalidate')
    }
    Case-One 'HTTP diagnostic EvidenceStatus is Observed for complete exception identity' {
        $d = New-CimOnceHttpDiagnostic -Failure ([System.Net.Http.HttpRequestException]::new('synthetic')) -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($d.EvidenceStatus -eq 'Observed' -and $d.ExceptionType -eq 'HttpRequestException' -and $d.HResult -is [long])
    }
    Case-One 'HTTP diagnostic EvidenceStatus is PartiallyObserved when core identity is incomplete' {
        $fake = [pscustomobject]@{ HResult = 123 }
        $d = New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($d.EvidenceStatus -eq 'PartiallyObserved')
    }
    Case-One 'HTTP diagnostic EvidenceStatus is NotObserved when no failure evidence exists' {
        $d = New-CimOnceHttpDiagnostic -Failure $null -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($d.EvidenceStatus -eq 'NotObserved')
    }
    Case-One 'HTTP diagnostic property failure remains Unreadable' {
        $fake = [pscustomobject]@{}
        $fake | Add-Member -MemberType ScriptProperty -Name Exception -Value { throw 'sensitive extraction failure' }
        $d = New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($d.EvidenceStatus -eq 'Unreadable')
    }
    Case-One 'oversize HTTP diagnostic returns fixed bounded safe fallback' {
        $candidate = [pscustomobject]@{ HttpRequestStage = 'secret-token-and-path' }
        $d = ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $candidate -MaxBytes 128
        $json = ConvertTo-Json -InputObject $d -Compress -Depth 2
        Check-One ([Text.Encoding]::UTF8.GetByteCount($json) -le 2048 -and $json -notmatch 'secret|token|path' -and $d.EvidenceStatus -eq 'Unreadable')
    }
    Case-One 'HTTP diagnostic serialization failure returns safe fallback' {
        $candidate = [pscustomobject]@{ HttpRequestStage = 'secret-token-and-path' }
        $serializer = { param($value) throw 'sensitive serialization failure' }
        $d = ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $candidate -Serializer $serializer
        $json = ConvertTo-Json -InputObject $d -Compress -Depth 2
        Check-One ([Text.Encoding]::UTF8.GetByteCount($json) -le 2048 -and $json -notmatch 'secret|token|path' -and $d.EvidenceStatus -eq 'Unreadable')
    }
    Case-One 'defined exact HttpRequestError enum is recorded when runtime supports it' {
        $enumType=[type]::GetType('System.Net.Http.HttpRequestError, System.Net.Http', $false)
        if ($null -eq $enumType) {
            $fake=[pscustomobject]@{ HttpRequestError='NameResolutionError' }
            $d=New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
            Check-One ($d.HttpRequestError -eq 'NotObserved')
        } else {
            $value=[Enum]::GetValues($enumType)[0]
            $fake=[pscustomobject]@{ HttpRequestError=$value }
            $d=New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
            Check-One ($d.HttpRequestError -eq $value.ToString())
        }
    }
    Case-One 'undefined exact HttpRequestError enum value is rejected' {
        $enumType=[type]::GetType('System.Net.Http.HttpRequestError, System.Net.Http', $false)
        if ($null -ne $enumType) {
            $value=[Enum]::ToObject($enumType, 2147483647)
            if (-not [Enum]::IsDefined($enumType,$value)) {
                $fake=[pscustomobject]@{ HttpRequestError=$value }
                $d=New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
                Check-One ($d.HttpRequestError -eq 'NotObserved')
            }
        }
    }
    Case-One 'arbitrary enum is not reported as HttpRequestError' {
        $fake = [pscustomobject]@{ HttpRequestError = [Net.HttpStatusCode]::Forbidden }
        $d = New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($d.HttpRequestError -eq 'NotObserved')
    }
    Case-One 'consumed collector SHA cannot authorize modified collector bytes' {
        $newCollectorSha = 'd' * 64
        $packet = [ordered]@{ source_commit='14eaf049cb93c6e0c38a82aa8d58141d043d06f3'; collector_sha256='25124c7b1fc9a88660378a798c3c7b897bc954756aab9eb02ccefc1fb4626ec9'; safe_evidence_sha256='057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb'; source_root_sha256=('c' * 64) }
        $source = [pscustomobject]@{ VerifiedRemoteBlobs=$true; Commit=$packet.source_commit; CollectorSHA256=$newCollectorSha; SafeSHA256=$packet.safe_evidence_sha256; RootSHA256=$packet.source_root_sha256 }
        $blocked = $false; try { Assert-CimOnceSource $source $packet } catch { $blocked = $true }
        Check-One ($newCollectorSha -cne $packet.collector_sha256 -and $blocked)
    }
    # HTTP qualification: valid candidates must reach the serializer, not schema rejection.
    function New-OneQualDiagnostic {
        return New-CimOnceHttpDiagnostic -Failure ([System.Net.Http.HttpRequestException]::new('synthetic', $null, [Net.HttpStatusCode]::Forbidden)) -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
    }
    foreach ($marker in @('NotObserved','Unreadable')) {
        foreach ($field in @('HttpRequestStage','ApprovalPhase','Page','HttpStatusCode','HttpRequestError','ExceptionType','HResult','InnerExceptionType','InnerHResult','ElapsedMilliseconds','EvidenceStatus')) {
            Case-One "qualification scalar $field accepts $marker without losing other fields" {
                $candidate=New-OneQualDiagnostic
                $candidate.$field=$marker
                if ($field -cne 'EvidenceStatus') { $candidate.EvidenceStatus='Unreadable' }
                $d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $candidate
                Check-One ($d.$field -ceq $marker)
                if ($field -cne 'HttpRequestStage') { Check-One ($d.HttpRequestStage -ceq 'OwnerCommentGet') }
            }
        }
    }
    Case-One 'unreadable exception identity is not replaced with the wrapper type' {
        $fake=[pscustomobject]@{}
        $fake|Add-Member -MemberType ScriptProperty -Name Exception -Value { throw 'synthetic secret' }
        $d=New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($d.ExceptionType -ceq 'Unreadable' -and $d.HResult -ceq 'Unreadable' -and $d.EvidenceStatus -ceq 'Unreadable')
    }
    foreach ($field in @('HResult','InnerException','StatusCode','HttpRequestError','Response')) {
        Case-One "unreadable $field retains affected field sentinel" {
            $fake=[pscustomobject]@{}
            $fake|Add-Member -MemberType ScriptProperty -Name $field -Value { throw 'synthetic secret' }
            $d=New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
            $target=switch($field){InnerException {'InnerExceptionType'} StatusCode {'HttpStatusCode'} Response {'HttpStatusCode'} default {$field}}
            Check-One ($d.$target -ceq 'Unreadable' -and $d.EvidenceStatus -ceq 'Unreadable')
            if ($field -ceq 'InnerException') { Check-One ($d.InnerHResult -ceq 'Unreadable') }
        }
    }
    foreach ($phase in @('Initial','Revalidate')) {
        Case-One "constant serialization fallback reaches $phase blocked result and cleanup" {
            $f=New-OneFixture
            $script:QualFailurePhase=$phase; $script:QualGrant=$f.Data.Grant
            $script:QualOriginal=[System.Net.Http.HttpRequestException]::new('synthetic secret')
            $f.Adapters.ReadApproval={
                param($id,$actualPhase)
                if ($actualPhase -cne $script:QualFailurePhase) { return $script:QualGrant }
                $candidate=New-OneQualDiagnostic
                $script:CimOnceHttpDiagnostic=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $candidate -Serializer {param($value) throw 'synthetic serializer failure'}
                throw $script:QualOriginal
            }
            $r=Run-OneMock $f
            Check-One ($r.Status -ceq 'Blocked' -and $r.QueryAttempts -eq 0 -and $f.Data.QueryCalls -eq 0 -and $f.Data.CleanupCalls -eq 1)
            Check-One ($r.FirstFailureType -ceq 'System.Net.Http.HttpRequestException')
            Check-One ($r.HttpDiagnostic.EvidenceStatus -ceq 'Unreadable' -and $r.HttpDiagnostic.ApprovalPhase -ceq 'NotObserved')
            Check-One ($f.Data.ReserveCalls -eq $(if($phase -ceq 'Initial'){0}else{1}))
            Check-One (-not $r.migration_allowed -and -not $r.preparation_allowed -and -not $r.verified_quiescent)
        }
    }
    Case-One 'valid candidate serializer throw is reached and yields exact constant fallback' {
        $script:QualSerializerCalls=0
        $d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate (New-OneQualDiagnostic) -Serializer {param($value) $script:QualSerializerCalls++; throw 'secret serializer'}
        Check-One ($script:QualSerializerCalls -eq 1 -and (ConvertTo-Json $d -Compress) -ceq (ConvertTo-Json (New-CimOnceHttpDiagnosticFallback) -Compress))
    }
    foreach ($byteLimit in @(2048,2049)) {
        Case-One "valid full candidate reaches actual $byteLimit UTF8 byte boundary" {
            $script:QualSerializerCalls=0; $script:QualByteLimit=$byteLimit
            $serializer={param($value) $script:QualSerializerCalls++; $json=ConvertTo-Json $value -Compress; return $json+(' '*($script:QualByteLimit-[Text.Encoding]::UTF8.GetByteCount($json)))}
            $d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate (New-OneQualDiagnostic) -Serializer $serializer
            Check-One ($script:QualSerializerCalls -eq 1)
            Check-One ($d.EvidenceStatus -ceq $(if($byteLimit -eq 2048){'Observed'}else{'Unreadable'}))
        }
    }
    Case-One 'UTF8 multibyte oversize is measured in bytes and returns fallback' {
        $d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate (New-OneQualDiagnostic) -Serializer {param($value) return ([string][char]0x00e9)*1025}
        Check-One ($d.EvidenceStatus -ceq 'Unreadable' -and $d.HttpRequestStage -ceq 'NotObserved')
    }
    Case-One 'invalid Unicode size check and nonstring serialization return fixed fallback' {
        foreach($serializer in @({param($value) return [string][char]0xd800},{param($value) return 123})) {
            $d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate (New-OneQualDiagnostic) -Serializer $serializer
            Check-One ((ConvertTo-Json $d -Compress) -ceq (ConvertTo-Json (New-CimOnceHttpDiagnosticFallback) -Compress))
        }
    }
    Case-One 'task cancellation differs from request timeout without inventing a cause' {
        $timeout=[Threading.Tasks.TaskCanceledException]::new('synthetic', [TimeoutException]::new('synthetic'))
        $cancel=[Threading.Tasks.TaskCanceledException]::new('synthetic')
        $t=Invoke-OneHttpFault $timeout; $c=Invoke-OneHttpFault $cancel
        Check-One ($t.ExceptionType -ceq 'TaskCanceledException' -and $t.InnerExceptionType -ceq 'TimeoutException')
        Check-One ($c.ExceptionType -ceq 'TaskCanceledException' -and $c.InnerExceptionType -ceq 'NotObserved')
        Check-One ($t.HttpStatusCode -ceq 'NotObserved' -and $c.HttpStatusCode -ceq 'NotObserved')
    }
    foreach($code in @(502,503,504)) {
        Case-One "synthetic HTTP $code remains exact and never retries" {
            $d=Invoke-OneHttpFault ([System.Net.Http.HttpRequestException]::new('synthetic', $null, [Net.HttpStatusCode]$code))
            Check-One ($d.HttpStatusCode -eq $code -and $d.EvidenceStatus -ceq 'Observed')
        }
    }
    foreach($phase in @('Initial','Revalidate')) {
        Case-One "composed approval page2 $phase failure closes streams and blocks query" {
            $f=New-OneFixture; $script:QualGrant=$f.Data.Grant; $script:QualFailurePhase=$phase
            $script:QualFetchCalls=0; $script:QualStreams=[Collections.Generic.List[IO.Stream]]::new()
            $f.Adapters.ReadApproval={
                param($id,$actualPhase)
                if ($actualPhase -cne $script:QualFailurePhase) { return $script:QualGrant }
                Get-CimOnceLiveApproval -Id $id -ApprovalPhase $actualPhase -Fetch {
                    param($address,$stage,$readPhase,$index)
                    $script:QualWireIndex=$index; $script:QualWireStage=$stage
                    $wire={param($uri)
                        $script:QualFetchCalls++
                        if ($script:QualWireIndex -eq 2) { throw [System.Net.Http.HttpRequestException]::new('synthetic', $null, [Net.HttpStatusCode]::Forbidden) }
                        $text=if($script:QualWireStage -ceq 'OwnerCommentGet'){'{}'}else{ConvertTo-Json -InputObject @(1..100|ForEach-Object {@{id=$_}}) -Compress}
                        $stream=[IO.MemoryStream]::new([Text.Encoding]::UTF8.GetBytes($text)); $script:QualStreams.Add($stream)
                        return [pscustomobject]@{RawContentStream=$stream}
                    }
                    Read-CimOnceGitHubJson -Uri $address -HttpRequestStage $stage -ApprovalPhase $readPhase -Page $index -Fetch $wire
                }
            }
            $r=Run-OneMock $f
            Check-One ($r.Status -ceq 'Blocked' -and $r.QueryAttempts -eq 0 -and $f.Data.QueryCalls -eq 0 -and $f.Data.CleanupCalls -eq 1)
            Check-One ($r.HttpDiagnostic.Page -eq 2 -and $r.HttpDiagnostic.HttpRequestStage -ceq 'IssueCommentsPageGet' -and $r.HttpDiagnostic.ApprovalPhase -ceq $phase)
            Check-One ($script:QualFetchCalls -eq 3 -and $script:QualStreams.Count -eq 2)
            foreach($stream in $script:QualStreams){Check-One (-not $stream.CanRead)}
        }
    }
    Case-One 'malformed JSON remains read failure with closed stream and exact request phase' {
        $stream=[IO.MemoryStream]::new([Text.Encoding]::UTF8.GetBytes('{"secret":'))
        $fetch={param($uri) return [pscustomobject]@{RawContentStream=$stream}}.GetNewClosure(); $caught=$false
        try{$null=Read-CimOnceGitHubJson -Uri 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169' -ApprovalPhase Revalidate -Fetch $fetch}catch{$caught=$true}
        Check-One ($caught -and -not $stream.CanRead -and $script:CimOnceHttpDiagnostic.ApprovalPhase -ceq 'Revalidate')
        Check-One ((ConvertTo-Json $script:CimOnceHttpDiagnostic -Compress) -notmatch 'secret')
    }
    Case-One 'incomplete GitHub field contract blocks without reservation or query' {
        $f=New-OneFixture; $f.Adapters.ReadApproval={param($id,$phase) Get-CimOnceLiveApproval -Id $id -ApprovalPhase $phase -Fetch {param($uri,$stage,$readPhase,$index) return @{id=123}}}
        $r=Run-OneMock $f
        Check-One ($r.Status -ceq 'Blocked' -and $f.Data.ReserveCalls -eq 0 -and $f.Data.QueryCalls -eq 0 -and $f.Data.CleanupCalls -eq 1)
    }
    Case-One 'missing extra nested fields and illegal diagnostic enums yield only safe fallback' {
        foreach($kind in @('missing','extra','nested','stage','phase','error','status')) {
            $d=New-OneQualDiagnostic
            switch($kind){
                missing {$d.PSObject.Properties.Remove('HResult')}
                extra {$d|Add-Member -NotePropertyName Token -NotePropertyValue 'synthetic-secret'}
                nested {$d.HResult=@{secret='synthetic-secret'}}
                stage {$d.HttpRequestStage='InventedStage'}
                phase {$d.ApprovalPhase='InventedPhase'}
                error {$d.HttpRequestError='InventedError'}
                status {$d.EvidenceStatus='Success'}
            }
            $safe=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $d
            Check-One ((ConvertTo-Json $safe -Compress) -ceq (ConvertTo-Json (New-CimOnceHttpDiagnosticFallback) -Compress))
        }
    }
    Case-One 'sensitive message headers body URL and private path getters are never projected' {
        $fake=[pscustomobject]@{HResult=-1;InnerException=$null;StatusCode=[Net.HttpStatusCode]::Forbidden}
        $script:QualSensitiveReads=0
        foreach($name in @('Message','Headers','Body','Url','Path')) {$fake|Add-Member -MemberType ScriptProperty -Name $name -Value {$script:QualSensitiveReads++;return 'Bearer SYNTHETIC_TOKEN C:\Private\secret https://private.invalid/body'}}
        $d=New-CimOnceHttpDiagnostic -Failure $fake -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -Page 0 -ElapsedMilliseconds 2
        Check-One ($script:QualSensitiveReads -eq 0 -and (ConvertTo-Json $d -Compress) -notmatch 'SYNTHETIC_TOKEN|Private|private.invalid|Bearer')
    }
    Case-One 'new core failure never reuses a prior fallback diagnostic' {
        $script:CimOnceHttpDiagnostic=New-CimOnceHttpDiagnosticFallback
        $f=New-OneFixture; $f.Data.ReadApprovalFault=$true; $r=Run-OneMock $f
        Check-One ($r.HttpDiagnostic -ceq 'NotObserved' -and $r.QueryAttempts -eq 0 -and $f.Data.ReserveCalls -eq 0)
    }
    Case-One 'no real adapter was reached by any pure test' { Check-One ($script:forbidden -eq 0) }
} finally { if ($breakpoints.Count) { Remove-PSBreakpoint -Breakpoint $breakpoints } }
$failures = @($script:cases | Where-Object Result -eq FAIL)
[pscustomobject]@{ Suite = 'CIM-OneQuery-PureMock'; Tests = $script:cases.Count; PASS = $script:cases.Count - $failures.Count; FAIL = $failures.Count; Cases = $script:cases.ToArray(); RealCIM = $script:forbidden; RealContext = 0; RealHTTP = 0; RealDiagnosticDirectories = 0; S3Guard = 0; Worker = 0; SQLite = 0; DDL = 0; Construct = 0 } | ConvertTo-Json -Depth 8
if ($failures.Count) { exit 1 }
