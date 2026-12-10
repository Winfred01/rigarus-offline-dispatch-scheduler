param([switch]$ExecuteOnce, [string]$OwnerApprovalId)

# Test-only diagnostic. Dot-source imports definitions without admitting a run.
function Get-CimOncePolicy {
    return [ordered]@{
        Plan = 'AM1-CIM-ONEQUERY-v1'; Output = '.local/cim-onequery-v1'
        Environment = 'Windows11-x64-build26200-PowerShell7.6.9-Core-FullLanguage-NonAdmin-workspace'
        SafeSHA256 = '057cc74c1131284976c1d3dfbcc3945488d8f7c941c5797910b8c350ead6dccb'
        CmdletSHA256 = '88358dbf6c0dffa1061041f2df43f01b203edf87326d20ee983d73527978bf1c'
        IssueUrl = 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/169'
        Filter = "Name='Rigarus.Sidecar.exe'"
    }
}

function ConvertFrom-CimOnceUtc {
    param([string]$Value)
    if ($Value -cnotmatch '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$') { throw 'APPROVAL_UTC' }
    return [DateTimeOffset]::ParseExact($Value, "yyyy-MM-dd'T'HH:mm:ss'Z'", [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AssumeUniversal)
}

function Read-CimOncePacket {
    param([string]$Body)
    if ($Body.Length -gt 16384 -or $Body -cnotmatch '(?s)\A\s*<!-- RIGARUS-CIM-ONEQUERY-APPROVAL -->\s*(\{.*\})\s*<!-- END-RIGARUS-CIM-ONEQUERY-APPROVAL -->\s*\z') { throw 'APPROVAL_PACKET' }
    $json = $Matches[1]
    $required = @('format', 'decision', 'plan', 'source_commit', 'collector_sha256', 'safe_evidence_sha256', 'cim_cmdlets_sha256', 'source_root_sha256', 'not_before', 'expires_at', 'environment', 'query_class', 'query_filter', 'operation_timeout_sec', 'output_directory', 'result_policy')
    $document = [Text.Json.JsonDocument]::Parse($json)
    try {
        if ($document.RootElement.ValueKind -ne [Text.Json.JsonValueKind]::Object) { throw 'APPROVAL_OBJECT' }
        $packet = [Collections.Generic.Dictionary[string, object]]::new([StringComparer]::Ordinal)
        foreach ($property in $document.RootElement.EnumerateObject()) {
            if ($property.Name -cnotin $required -or $packet.ContainsKey($property.Name)) { throw 'APPROVAL_FIELDS' }
            if ($property.Name -ceq 'operation_timeout_sec') {
                $number = 0
                if ($property.Value.ValueKind -ne [Text.Json.JsonValueKind]::Number -or -not $property.Value.TryGetInt32([ref]$number)) { throw 'APPROVAL_TIMEOUT_TYPE' }
                $packet.Add($property.Name, $number)
            } else {
                if ($property.Value.ValueKind -ne [Text.Json.JsonValueKind]::String) { throw 'APPROVAL_STRING_TYPE' }
                $packet.Add($property.Name, $property.Value.GetString())
            }
        }
        if ($packet.Count -ne $required.Count) { throw 'APPROVAL_MISSING_FIELD' }
        return $packet
    } finally { $document.Dispose() }
}

function Assert-CimOnceApproval {
    param($Envelope, [string]$Id, [DateTimeOffset]$Now)
    $policy = Get-CimOncePolicy
    if ($Id -cnotmatch '^[1-9][0-9]{9,19}$' -or $Id -in @('7533974554', '7530720655', '7506863376', '7500593368', '7478868548')) { throw 'NEW_CIM_OWNER_APPROVAL_REQUIRED' }
    if ($Envelope.Id -cne $Id -or $Envelope.Author -cne 'Winfred01' -or $Envelope.Association -cne 'OWNER' -or $Envelope.IssueUrl -cne $policy.IssueUrl) { throw 'OWNER_IDENTITY' }
    if ($Envelope.LatestId -cne $Id -or $Envelope.CreatedUtc -cne $Envelope.UpdatedUtc) { throw 'APPROVAL_NOT_LATEST_OR_EDITED' }
    $packet = Read-CimOncePacket $Envelope.Body
    if ($packet['format'] -cne 'rigarus-cim-onequery-owner-v1' -or $packet['decision'] -cne 'APPROVED' -or $packet['plan'] -cne $policy.Plan) { throw 'APPROVAL_SCOPE' }
    if ($packet['source_commit'] -cnotmatch '^[a-f0-9]{40}$' -or $packet['source_commit'] -ceq '7bfed63b636e6de615f2d1d1177e8bf45432f29f' -or $packet['collector_sha256'] -cnotmatch '^[a-f0-9]{64}$' -or $packet['source_root_sha256'] -cnotmatch '^[a-f0-9]{64}$') { throw 'APPROVAL_SOURCE' }
    if ($packet['safe_evidence_sha256'] -cne $policy.SafeSHA256 -or $packet['cim_cmdlets_sha256'] -cne $policy.CmdletSHA256 -or $packet['environment'] -cne $policy.Environment) { throw 'APPROVAL_DEPENDENCY' }
    if ($packet['query_class'] -cne 'Win32_Process' -or $packet['query_filter'] -cne $policy.Filter -or $packet['operation_timeout_sec'] -ne 5 -or $packet['output_directory'] -cne $policy.Output -or $packet['result_policy'] -cne 'CountOnly-NoProcessMetadata-DiagnosticOnly') { throw 'APPROVAL_QUERY_OR_PATH' }
    $start = ConvertFrom-CimOnceUtc $packet['not_before']
    $end = ConvertFrom-CimOnceUtc $packet['expires_at']
    $created = ConvertFrom-CimOnceUtc $Envelope.CreatedUtc
    if ($start -gt $Now -or $Now -ge $end -or $end -le $start -or ($end - $start).TotalHours -gt 24 -or $created -lt $start -or $created -gt $Now -or $created -ge $end) { throw 'APPROVAL_WINDOW' }
    return $packet
}

function Assert-CimOnceSource {
    param($Source, $Packet)
    if ($Source.VerifiedRemoteBlobs -cne $true -or $Source.Commit -cne $Packet['source_commit'] -or $Source.CollectorSHA256 -cne $Packet['collector_sha256'] -or $Source.SafeSHA256 -cne $Packet['safe_evidence_sha256'] -or $Source.RootSHA256 -cne $Packet['source_root_sha256']) { throw 'SOURCE_IDENTITY' }
}

function Assert-CimOnceContext {
    param($Context)
    $policy = Get-CimOncePolicy
    if ($Context.PowerShellVersion -cne '7.6.9' -or $Context.PSEdition -cne 'Core' -or $Context.OSBuild -ne 26200 -or $Context.ProcessArchitecture -cne 'x64' -or $Context.LanguageMode -cne 'FullLanguage' -or $Context.PermissionProfile -cne ':workspace' -or $Context.IsAdministrator -isnot [bool] -or $Context.IsAdministrator -or $Context.CimCmdletSHA256 -cne $policy.CmdletSHA256) { throw 'EXECUTION_CONTEXT' }
}

function Invoke-CimOnceCore {
    param([switch]$Admit, [string]$ApprovalId, [Collections.IDictionary]$Adapters)
    $state = [ordered]@{
        Format = 'rigarus-cim-onequery-result-v1'; Plan = 'AM1-CIM-ONEQUERY-v1'
        Status = 'Blocked'; HttpDiagnostic = 'NotObserved'; QueryAttempts = 0; QueryOutcome = 'NotRun'; ResultCount = 'NotObserved'
        AttemptReserved = $false; PreContextSaved = $false; ErrorPersistence = 'NotRun'; Critical = 'NotObserved'
        FirstFailureStage = 'Admission'; FirstFailureType = 'NotAuthorized'
        SecondaryFailures = [Collections.Generic.List[object]]::new(); SourceHandlesClosed = 'NotObserved'; OutcomeSaved = $false
        FormalDedupPassed = $false; ConstructAllowed = $false; S3GuardCreated = $false
        migration_allowed = $false; preparation_allowed = $false; verified_quiescent = $false
    }
    # No adapter, filesystem, HTTP or Host observation when default-closed.
    if (-not $Admit -or [string]::IsNullOrWhiteSpace($ApprovalId) -or $ApprovalId -cnotmatch '^[1-9][0-9]{9,19}$' -or $ApprovalId -in @('7533974554', '7530720655', '7506863376', '7500593368', '7478868548')) { return [pscustomobject]$state }
    $script:CimOnceHttpDiagnostic='NotObserved'
    $phase = 'Approval'; $reservation = $null; $lastNow = $null
    try {
        foreach ($name in @('Now', 'ReadApproval', 'VerifySource', 'Observe', 'Reserve', 'SaveBefore', 'Query', 'SaveError', 'SaveOutcome', 'Cleanup')) {
            if (-not $Adapters.Contains($name) -or $Adapters[$name] -isnot [scriptblock]) { throw 'ADAPTER_CONTRACT' }
        }
        $now = & $Adapters.Now
        if ($now -isnot [DateTimeOffset]) { throw 'CLOCK_TYPE' }; $lastNow = $now
        $grant = & $Adapters.ReadApproval $ApprovalId 'Initial'
        $packet = Assert-CimOnceApproval $grant $ApprovalId $now
        $phase = 'Source'
        Assert-CimOnceSource (& $Adapters.VerifySource $packet) $packet
        $phase = 'Context'
        $context = & $Adapters.Observe
        Assert-CimOnceContext $context
        $phase = 'Reserve'
        $reservation = [pscustomobject]@{ Created = $false; Root = $null }
        $reserved = & $Adapters.Reserve $reservation
        if ($reserved -cne $true -or $reservation.Created -cne $true) { throw 'EXCLUSIVE_RESERVATION' }
        $state.AttemptReserved = $true
        $phase = 'SaveBefore'
        if ((& $Adapters.SaveBefore $reservation $context $packet $ApprovalId $now) -cne $true) { throw 'PREQUERY_EVIDENCE_NOT_SAVED' }
        $state.PreContextSaved = $true
        $phase = 'SourceRecheck'
        Assert-CimOnceSource (& $Adapters.VerifySource $packet) $packet
        $phase = 'Revalidate'
        $again = & $Adapters.ReadApproval $ApprovalId 'Revalidate'
        $now = & $Adapters.Now
        if ($now -isnot [DateTimeOffset] -or $now -lt $lastNow) { throw 'CLOCK_ROLLBACK' }
        $null = Assert-CimOnceApproval $again $ApprovalId $now
        if ($again.Body -cne $grant.Body) { throw 'APPROVAL_CHANGED' }
        $phase = 'CimQuery'
        $state.QueryAttempts = 1
        $state.QueryOutcome = 'Unknown'
        # Sole call site; no loop, retry or fallback.
        $query = & $Adapters.Query
        if ($query.Outcome -ceq 'Succeeded' -and $query.Count -is [int] -and $query.Count -ge 0 -and $query.Count -le 1024) {
            $state.QueryOutcome = 'Succeeded'; $state.ResultCount = $query.Count
            $state.Status = 'Captured'; $state.FirstFailureStage = ''; $state.FirstFailureType = ''
        } elseif ($query.Outcome -ceq 'Failed' -and $query.Record -is [Management.Automation.ErrorRecord]) {
            $original = $query.Record
            $state.QueryOutcome = 'Failed'; $state.FirstFailureStage = 'CimQuery'; $state.FirstFailureType = $original.Exception.GetType().FullName
            $phase = 'SaveError'
            $saved = & $Adapters.SaveError $reservation $original $context
            $state.ErrorPersistence = $saved.Persistence; $state.Critical = $saved.Critical
            $requiredPresent = $true
            foreach ($key in @('ExceptionType', 'Message', 'FullyQualifiedErrorId', 'Category')) {
                if ($saved.Critical[$key] -in @('NotObserved', 'Unreadable', 'UnsupportedType', '') -or $null -eq $saved.Critical[$key]) { $requiredPresent = $false }
            }
            if ($saved.Critical.HResult -isnot [long] -or $saved.Critical.HResultHex -cnotmatch '^0x[0-9A-F]{8}$' -or $saved.Critical.NativeErrorCode -in @('Unreadable', 'UnsupportedType')) { $requiredPresent = $false }
            if ($saved.Persistence -ceq 'SavedWithinPolicy' -and $requiredPresent -and $state.FirstFailureType -ceq 'Microsoft.Management.Infrastructure.CimException') { $state.Status = 'CimFailureCaptured' }
            else { $state.Status = 'Incomplete' }
        } else { throw 'QUERY_RESULT_UNKNOWN' }
        if ($context.SessionId -isnot [int] -or $context.HostName -in @('NotObserved', 'Unreadable', '') -or $null -eq $context.HostName) { $state.Status = 'Incomplete' }
    } catch {
        $diagnosticPhase = if ($phase -ceq 'Approval') { 'Initial' } else { $phase }
        if ($phase -cin @('Approval','Revalidate') -and $script:CimOnceHttpDiagnostic -is [psobject]) {
            # The constant safe fallback deliberately has no invented phase.
            $d=$script:CimOnceHttpDiagnostic
            if ($d.ApprovalPhase -ceq $diagnosticPhase -or ($d.EvidenceStatus -ceq 'Unreadable' -and $d.ApprovalPhase -ceq 'NotObserved' -and $d.HttpRequestStage -ceq 'NotObserved')) { $state.HttpDiagnostic=$d }
        }
        if ($state.FirstFailureStage -in @('Admission', '')) { $state.FirstFailureStage = $phase; $state.FirstFailureType = $_.Exception.GetType().FullName }
        else { $state.SecondaryFailures.Add([pscustomobject]@{ Stage = $phase; Type = $_.Exception.GetType().FullName }) }
        if ($state.QueryAttempts -eq 0) { $state.Status = 'Blocked' }
        elseif ($phase -ceq 'CimQuery') { $state.Status = 'Unknown' }
        else { $state.Status = 'Incomplete' }
    } finally {
        # A partial directory creation consumes this attempt even if Reserve throws.
        if ($null -ne $reservation -and $reservation.Created -ceq $true) { $state.AttemptReserved = $true }
        # Only source handles owned by this invocation; no process termination.
        try {
            if ($null -ne $Adapters -and $Adapters.Contains('Cleanup')) {
                if ((& $Adapters.Cleanup) -cne $true) { throw 'SOURCE_CLEANUP_UNPROVEN' }
                $state.SourceHandlesClosed = $true
            }
        } catch {
            $state.SourceHandlesClosed = 'Unknown'
            $state.SecondaryFailures.Add([pscustomobject]@{ Stage = 'Cleanup'; Type = $_.Exception.GetType().FullName })
            if ($state.FirstFailureStage -eq '') { $state.FirstFailureStage = 'Cleanup'; $state.FirstFailureType = $_.Exception.GetType().FullName }
            if ($state.QueryAttempts -gt 0) { $state.Status = 'Incomplete' }
        }
        if ($state.AttemptReserved) {
            try {
                if ((& $Adapters.SaveOutcome $reservation $state) -cne $true) { throw 'OUTCOME_NOT_SAVED' }
                $state.OutcomeSaved = $true
            } catch {
                $state.SecondaryFailures.Add([pscustomobject]@{ Stage = 'SaveOutcome'; Type = $_.Exception.GetType().FullName })
                if ($state.FirstFailureStage -eq '') { $state.FirstFailureStage = 'SaveOutcome'; $state.FirstFailureType = $_.Exception.GetType().FullName }
                if ($state.QueryAttempts -gt 0) { $state.Status = 'Incomplete' }
            }
        }
    }
    return [pscustomobject]$state
}

function Get-CimOnceHttpSafeProperty {
    param($Object, [string]$Name)
    if ($Name -cnotin @('Exception','StatusCode','HttpRequestError','HResult','InnerException','Response')) { return [pscustomobject]@{ Status='Unreadable'; Value=$null } }
    try {
        if ($null -eq $Object) { return [pscustomobject]@{ Status='NotObserved'; Value=$null } }
        $p=$Object.PSObject.Properties[$Name]
        if ($null -eq $p) { return [pscustomobject]@{ Status='NotObserved'; Value=$null } }
        if ($p.MemberType -eq 'ScriptProperty') { return [pscustomobject]@{ Status='Unreadable'; Value=$null } }
        $cp=$Object.GetType().GetProperty($Name)
        $v=if ($null -ne $cp) { $cp.GetValue($Object) } else { $p.Value }
        if ($null -eq $v) { return [pscustomobject]@{ Status='NotObserved'; Value=$null } }
        return [pscustomobject]@{ Status='Observed'; Value=$v }
    } catch { return [pscustomobject]@{ Status='Unreadable'; Value=$null } }
}
function New-CimOnceHttpDiagnosticFallback {
    return [pscustomobject][ordered]@{
        HttpRequestStage='NotObserved'; ApprovalPhase='NotObserved'; Page='NotObserved';
        HttpStatusCode='NotObserved'; HttpRequestError='NotObserved'; ExceptionType='NotObserved';
        HResult='NotObserved'; InnerExceptionType='NotObserved'; InnerHResult='NotObserved';
        ElapsedMilliseconds='NotObserved'; EvidenceStatus='Unreadable'
    }
}
function ConvertTo-CimOnceBoundedHttpDiagnostic {
    param($Candidate, [int]$MaxBytes=2048, [scriptblock]$Serializer)
    $fallback=New-CimOnceHttpDiagnosticFallback
    try {
        if ($MaxBytes -lt 1) { return $fallback }
        $MaxBytes=[Math]::Min(2048,$MaxBytes)
        $allowed=@('HttpRequestStage','ApprovalPhase','Page','HttpStatusCode','HttpRequestError','ExceptionType','HResult','InnerExceptionType','InnerHResult','ElapsedMilliseconds','EvidenceStatus')
        $unknown=@('NotObserved','Unreadable')
        if ($null -eq $Candidate) { return $fallback }
        $properties=@($Candidate.PSObject.Properties)
        if ($properties.Count -ne $allowed.Count) { return $fallback }
        foreach ($name in $allowed) { if ($null -eq $Candidate.PSObject.Properties[$name]) { return $fallback } }
        if ($Candidate.HttpRequestStage -cnotin @('NotObserved','Unreadable','OwnerCommentGet','IssueCommentsPageGet') -or $Candidate.ApprovalPhase -cnotin @('NotObserved','Unreadable','Initial','Revalidate')) { return $fallback }
        if ($Candidate.Page -cnotin $unknown -and ($Candidate.Page -isnot [int] -or $Candidate.Page -lt 1 -or $Candidate.Page -gt 5)) { return $fallback }
        if ($Candidate.HttpRequestStage -ceq 'OwnerCommentGet' -and $Candidate.Page -cnotin $unknown) { return $fallback }
        if ($Candidate.HttpStatusCode -cnotin $unknown -and ($Candidate.HttpStatusCode -isnot [int] -or $Candidate.HttpStatusCode -lt 100 -or $Candidate.HttpStatusCode -gt 599)) { return $fallback }
        if ($Candidate.HttpRequestError -cnotin $unknown) {
            if ($Candidate.HttpRequestError -cnotmatch '^[A-Za-z][A-Za-z0-9_]{0,63}$') { return $fallback }
            $errorType=[type]::GetType('System.Net.Http.HttpRequestError, System.Net.Http', $false); $parsed=$null
            if ($null -eq $errorType -or -not [Enum]::TryParse($errorType,[string]$Candidate.HttpRequestError,[ref]$parsed) -or -not [Enum]::IsDefined($errorType,$parsed)) { return $fallback }
        }
        foreach ($name in @('ExceptionType','InnerExceptionType')) { if ($Candidate.$name -cnotin $unknown -and $Candidate.$name -cnotmatch '^[A-Za-z][A-Za-z0-9_.]{0,79}$') { return $fallback } }
        foreach ($name in @('HResult','InnerHResult','ElapsedMilliseconds')) { if ($Candidate.$name -cnotin $unknown -and $Candidate.$name -isnot [long]) { return $fallback } }
        foreach ($name in @('HResult','InnerHResult')) { if ($Candidate.$name -cnotin $unknown -and ($Candidate.$name -lt [int]::MinValue -or $Candidate.$name -gt [int]::MaxValue)) { return $fallback } }
        if ($Candidate.ElapsedMilliseconds -cnotin $unknown -and ($Candidate.ElapsedMilliseconds -lt 0 -or $Candidate.ElapsedMilliseconds -gt 60000)) { return $fallback }
        if ($Candidate.EvidenceStatus -cnotin @('Observed','PartiallyObserved','NotObserved','Unreadable')) { return $fallback }
        $safe=[pscustomobject][ordered]@{
            HttpRequestStage=$Candidate.HttpRequestStage; ApprovalPhase=$Candidate.ApprovalPhase; Page=$Candidate.Page
            HttpStatusCode=$Candidate.HttpStatusCode; HttpRequestError=$Candidate.HttpRequestError; ExceptionType=$Candidate.ExceptionType
            HResult=$Candidate.HResult; InnerExceptionType=$Candidate.InnerExceptionType; InnerHResult=$Candidate.InnerHResult
            ElapsedMilliseconds=$Candidate.ElapsedMilliseconds; EvidenceStatus=$Candidate.EvidenceStatus
        }
        $json=if ($null -ne $Serializer) { & $Serializer $safe } else { ConvertTo-Json -InputObject $safe -Depth 2 -Compress -ErrorAction Stop }
        if ($json -isnot [string]) { return $fallback }
        $bytes=[Text.UTF8Encoding]::new($false,$true).GetByteCount($json)
        if ($bytes -gt $MaxBytes) { return $fallback }
        return $safe
    } catch { return $fallback }
}
function New-CimOnceHttpDiagnostic {
    param($Failure,[string]$HttpRequestStage,[string]$ApprovalPhase,[int]$Page,[long]$ElapsedMilliseconds)
    $d=[ordered]@{HttpRequestStage='NotObserved';ApprovalPhase='NotObserved';Page='NotObserved';HttpStatusCode='NotObserved';HttpRequestError='NotObserved';ExceptionType='NotObserved';HResult='NotObserved';InnerExceptionType='NotObserved';InnerHResult='NotObserved';ElapsedMilliseconds='NotObserved';EvidenceStatus='NotObserved'}
    $unreadable=$false
    try {
        if ($HttpRequestStage -notin @('OwnerCommentGet','IssueCommentsPageGet') -or $ApprovalPhase -notin @('Initial','Revalidate')) { return New-CimOnceHttpDiagnosticFallback }
        $d.HttpRequestStage=$HttpRequestStage; $d.ApprovalPhase=$ApprovalPhase
        if ($HttpRequestStage -eq 'IssueCommentsPageGet' -and $Page -ge 1 -and $Page -le 5) { $d.Page=$Page }
        $d.ElapsedMilliseconds=[long][Math]::Min([Math]::Max(0,$ElapsedMilliseconds),60000)
        $x=Get-CimOnceHttpSafeProperty $Failure 'Exception'
        if ($x.Status -eq 'Observed') { $e=$x.Value } elseif ($x.Status -eq 'Unreadable') {
            $e=$null; $unreadable=$true
            foreach ($name in @('ExceptionType','HResult','InnerExceptionType','InnerHResult','HttpStatusCode','HttpRequestError')) { $d[$name]='Unreadable' }
        } else { $e=$Failure }
        $typeObserved=$false; $hresultObserved=$false
        if ($null -ne $e) {
            $name=$e.GetType().Name
            if ($name -cmatch '^[A-Za-z][A-Za-z0-9_.]{0,79}$') { $d.ExceptionType=$name; $typeObserved=$true }
            $h=Get-CimOnceHttpSafeProperty $e 'HResult'
            if ($h.Status -eq 'Observed' -and $h.Value -is [int]) { $d.HResult=[long]$h.Value; $hresultObserved=$true } elseif ($h.Status -eq 'Unreadable') { $d.HResult='Unreadable'; $unreadable=$true }
            $i=Get-CimOnceHttpSafeProperty $e 'InnerException'
            if ($i.Status -eq 'Observed') {
                $name=$i.Value.GetType().Name
                if ($name -cmatch '^[A-Za-z][A-Za-z0-9_.]{0,79}$') { $d.InnerExceptionType=$name }
                $ih=Get-CimOnceHttpSafeProperty $i.Value 'HResult'
                if ($ih.Status -eq 'Observed' -and $ih.Value -is [int]) { $d.InnerHResult=[long]$ih.Value } elseif ($ih.Status -eq 'Unreadable') { $d.InnerHResult='Unreadable'; $unreadable=$true }
            } elseif ($i.Status -eq 'Unreadable') { $d.InnerExceptionType='Unreadable'; $d.InnerHResult='Unreadable'; $unreadable=$true }
            $st=Get-CimOnceHttpSafeProperty $e 'StatusCode'
            if ($st.Status -eq 'Observed' -and $st.Value -is [enum]) { $v=[int]$st.Value; if ($v -ge 100 -and $v -le 599) { $d.HttpStatusCode=$v } } elseif ($st.Status -eq 'Unreadable') { $d.HttpStatusCode='Unreadable'; $unreadable=$true }
            if ($d.HttpStatusCode -eq 'NotObserved') {
                $rp=Get-CimOnceHttpSafeProperty $e 'Response'
                if ($rp.Status -eq 'Observed') { $st=Get-CimOnceHttpSafeProperty $rp.Value 'StatusCode'; if ($st.Status -eq 'Observed' -and $st.Value -is [enum]) { $v=[int]$st.Value; if ($v -ge 100 -and $v -le 599) { $d.HttpStatusCode=$v } } elseif ($st.Status -eq 'Unreadable') { $d.HttpStatusCode='Unreadable'; $unreadable=$true } } elseif ($rp.Status -eq 'Unreadable') { $d.HttpStatusCode='Unreadable'; $unreadable=$true }
            }
            $r=Get-CimOnceHttpSafeProperty $e 'HttpRequestError'
            if ($r.Status -eq 'Observed') {
                $httpRequestErrorType=[type]::GetType('System.Net.Http.HttpRequestError, System.Net.Http', $false)
                if ($null -ne $httpRequestErrorType -and $r.Value.GetType() -eq $httpRequestErrorType -and [Enum]::IsDefined($httpRequestErrorType,$r.Value)) { $name=$r.Value.ToString(); if ($name -cmatch '^[A-Za-z][A-Za-z0-9_]{0,63}$') { $d.HttpRequestError=$name } }
            } elseif ($r.Status -eq 'Unreadable') { $d.HttpRequestError='Unreadable'; $unreadable=$true }
        }
        if ($unreadable) { $d.EvidenceStatus='Unreadable' }
        elseif ($typeObserved -and $hresultObserved -and ($d.HttpStatusCode -ne 'NotObserved' -or $d.HttpRequestError -ne 'NotObserved')) { $d.EvidenceStatus='Observed' }
        elseif ($typeObserved -or $hresultObserved -or $d.HttpStatusCode -ne 'NotObserved' -or $d.HttpRequestError -ne 'NotObserved') { $d.EvidenceStatus='PartiallyObserved' }
        else { $d.EvidenceStatus='NotObserved' }
        return ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate ([pscustomobject]$d)
    } catch {
        $d.EvidenceStatus='Unreadable'
        return ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate ([pscustomobject]$d)
    }
}function Read-CimOnceGitHubJson {
    param([string]$Uri, [string]$HttpRequestStage = 'OwnerCommentGet', [string]$ApprovalPhase = 'Initial', [int]$Page = 0, [scriptblock]$Fetch = {
        param($Address)
        Invoke-WebRequest -Uri $Address -Method Get -Headers @{ Accept = 'application/vnd.github+json'; 'User-Agent' = 'Rigarus-CimOneQuery' } -TimeoutSec 5 -ErrorAction Stop
    })
    if ($Uri -cnotmatch '^https://api\.github\.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/') { throw 'GITHUB_SCOPE' }
    $script:CimOnceHttpDiagnostic = 'NotObserved'
    $timer = [Diagnostics.Stopwatch]::StartNew()
    $response = $null; $stream = $null; $memory = $null; $primary = $null; $decoded = $null
    try {
        $response = & $Fetch $Uri
        $stream = $response.RawContentStream
        if ($stream.Length -gt 2097152) { throw 'GITHUB_RESPONSE_LIMIT' }
        $stream.Position = 0
        $memory = [IO.MemoryStream]::new()
        $buffer = [byte[]]::new(8192)
        while (($count = $stream.Read($buffer, 0, $buffer.Length)) -gt 0) {
            if ($memory.Length + $count -gt 2097152) { throw 'GITHUB_RESPONSE_LIMIT' }
            $memory.Write($buffer, 0, $count)
        }
        $text = [Text.UTF8Encoding]::new($false, $true).GetString($memory.ToArray())
        $decoded = ConvertFrom-Json -InputObject $text -AsHashtable -DateKind String -Depth 32 -ErrorAction Stop
    } catch { $primary = $_ } finally {
        foreach ($resource in @($memory, $stream, $response)) {
            if ($resource -is [IDisposable]) { try { $resource.Dispose() } catch { if ($null -eq $primary) { $primary = $_ } } }
        }
        if ($null -ne $response -and $null -ne $response.PSObject.Properties['BaseResponse'] -and $response.BaseResponse -is [IDisposable]) {
            try { $response.BaseResponse.Dispose() } catch { if ($null -eq $primary) { $primary = $_ } }
        }
    }
    if ($null -ne $primary) { $timer.Stop(); $script:CimOnceHttpDiagnostic=New-CimOnceHttpDiagnostic -Failure $primary -HttpRequestStage $HttpRequestStage -ApprovalPhase $ApprovalPhase -Page $Page -ElapsedMilliseconds $timer.ElapsedMilliseconds; throw $primary }
    $timer.Stop()
    return $decoded
}

function Get-CimOnceLiveApproval {
    param([string]$Id, [ValidateSet('Initial','Revalidate')][string]$ApprovalPhase='Initial', [scriptblock]$Fetch)
    if ($Id -cnotmatch '^[1-9][0-9]{9,19}$') { throw 'OWNER_COMMENT_ID' }
    $base = 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler'
    if ($null -eq $Fetch) { $Fetch={ param($Address,$Stage,$Phase,$Index) Read-CimOnceGitHubJson -Uri $Address -HttpRequestStage $Stage -ApprovalPhase $Phase -Page $Index } }
    $comment = & $Fetch "$base/issues/comments/$Id" 'OwnerCommentGet' $ApprovalPhase 0
    $latest = $null
    for ($page = 1; $page -le 5; $page++) {
        $items = @(& $Fetch "$base/issues/169/comments?per_page=100&page=$page" 'IssueCommentsPageGet' $ApprovalPhase $page)
        foreach ($item in $items) { $latest = $item }
        if ($items.Count -lt 100) { break }
        if ($page -eq 5) { throw 'OWNER_COMMENT_PAGINATION_LIMIT' }
    }
    if ($null -eq $latest) { throw 'OWNER_COMMENTS_UNKNOWN' }
    return [pscustomobject]@{ Id = [string]$comment.id; Author = $comment.user.login; Association = $comment.author_association; IssueUrl = $comment.issue_url; Body = $comment.body; CreatedUtc = $comment.created_at; UpdatedUtc = $comment.updated_at; LatestId = [string]$latest.id }
}

function Get-CimOnceOwnContext {
    $context = [ordered]@{
        HostName = $Host.Name; PowerShellVersion = $PSVersionTable.PSVersion.ToString(); PSEdition = $PSVersionTable.PSEdition
        OSBuild = [Environment]::OSVersion.Version.Build; ProcessArchitecture = [Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture.ToString().ToLowerInvariant()
        LanguageMode = $ExecutionContext.SessionState.LanguageMode.ToString(); PermissionProfile = $env:CODEX_PERMISSION_PROFILE
        RequestedToolExecutionContext = 'NotObserved'; SessionId = 'NotObserved'; IsAdministrator = 'NotObserved'
        IntegrityLevel = 'NotObserved'; Elevated = 'NotObserved'; TokenType = 'NotObserved'; ImpersonationLevel = 'NotObserved'
        TokenObservation = 'OwnManagedIdentityOnly'; CimCmdletSHA256 = 'NotObserved'
    }
    $self = $null; $identity = $null
    try { $self = [Diagnostics.Process]::GetCurrentProcess(); $context.SessionId = $self.SessionId } catch { } finally { if ($null -ne $self) { $self.Dispose() } }
    try {
        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $context.IsAdministrator = ([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
        $context.ImpersonationLevel = $identity.ImpersonationLevel.ToString(); $context.AuthenticationType = $identity.AuthenticationType
        $context.IsSystem = $identity.IsSystem; $context.IsGuest = $identity.IsGuest; $context.UserSidPresent = $null -ne $identity.User
    } catch { } finally { if ($null -ne $identity) { $identity.Dispose() } }
    $command = Get-Command 'CimCmdlets\Get-CimInstance' -ErrorAction Stop
    if ($command.CommandType -ne 'Cmdlet' -or $command.Source -cne 'CimCmdlets') { throw 'CIM_COMMAND_IDENTITY' }
    $context.CimCmdletSHA256 = (Get-FileHash -LiteralPath $command.ImplementingType.Assembly.Location -Algorithm SHA256).Hash.ToLowerInvariant()
    return $context
}

function Invoke-CimOnceFixedQuery {
    try {
        $count = 0
        CimCmdlets\Get-CimInstance -ClassName Win32_Process -Filter "Name='Rigarus.Sidecar.exe'" -OperationTimeoutSec 5 -ErrorAction Stop | ForEach-Object {
            $count++
            if ($count -gt 1024) { throw 'CIM_RESULT_LIMIT' }
        }
        return [pscustomobject]@{ Outcome = 'Succeeded'; Count = $count }
    } catch { return [pscustomobject]@{ Outcome = 'Failed'; Record = $_ } }
}

function Assert-CimOncePath {
    param([string]$Path)
    $cursor = [IO.Path]::GetFullPath($Path)
    while ($cursor) {
        if (Test-Path -LiteralPath $cursor) {
            if (((Get-Item -LiteralPath $cursor -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'REPARSE_PATH' }
        }
        $cursor = Split-Path $cursor -Parent
    }
}

function New-CimOnceRealAdapters {
    param([string]$CollectorPath)
    $root = Split-Path (Split-Path $CollectorPath -Parent) -Parent
    $rootText = [IO.Path]::GetFullPath($root).TrimEnd([char[]]'\/').ToUpperInvariant()
    $rootHash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($rootText))).ToLowerInvariant()
    $safePath = Join-Path $root 'scripts/SafeEvidence.ps1'
    $output = Join-Path $root '.local/cim-onequery-v1'
    $pins = [Collections.Generic.Dictionary[string, object]]::new()
    $pathCheck = ${function:Assert-CimOncePath}
    $readGithub = ${function:Read-CimOnceGitHubJson}
    $safeCode = [pscustomobject]@{ Text = $null }
    $sourceLoader = {
        param($packet)
        if ($rootHash -cne $packet['source_root_sha256']) { throw 'SOURCE_ROOT_BINDING' }
        foreach ($pair in @(@('scripts/Collect-CimEvidenceOnce.ps1', $CollectorPath, 'collector_sha256'), @('scripts/SafeEvidence.ps1', $safePath, 'safe_evidence_sha256'))) {
            if (-not $pins.ContainsKey($pair[0])) {
                & $pathCheck $pair[1]
                $file = [IO.File]::Open($pair[1], [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
                try {
                    if ($file.Length -gt 65536) { throw 'SOURCE_SIZE' }
                    $bytes = [byte[]]::new([int]$file.Length); $file.ReadExactly($bytes, 0, $bytes.Length)
                    $null = [Text.UTF8Encoding]::new($false, $true).GetString($bytes)
                    $pins.Add($pair[0], [pscustomobject]@{ Stream = $file; Bytes = $bytes })
                    $file = $null
                } finally { if ($null -ne $file) { $file.Dispose() } }
            }
            $pin = $pins[$pair[0]]
            if (-not $pin.Stream.CanRead) { throw 'SOURCE_HANDLE_LOST' }
            $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($pin.Bytes)).ToLowerInvariant()
            if ($hash -cne $packet[$pair[2]]) { throw 'SOURCE_HASH' }
            $remote = & $readGithub ('https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/contents/' + $pair[0] + '?ref=' + $packet['source_commit'])
            $header = [Text.Encoding]::UTF8.GetBytes("blob $($pin.Bytes.Length)`0")
            $gitHash = [Convert]::ToHexString([Security.Cryptography.SHA1]::HashData([byte[]]($header + $pin.Bytes))).ToLowerInvariant()
            if ($remote.type -cne 'file' -or $remote.path -cne $pair[0] -or $remote.sha -cne $gitHash) { throw 'SOURCE_COMMIT_BLOB' }
        }
        if ($null -eq $safeCode.Text) { $safeCode.Text = [Text.UTF8Encoding]::new($false, $true).GetString($pins['scripts/SafeEvidence.ps1'].Bytes) }
        return [pscustomobject]@{ VerifiedRemoteBlobs = $true; Commit = $packet['source_commit']; CollectorSHA256 = $packet['collector_sha256']; SafeSHA256 = $packet['safe_evidence_sha256']; RootSHA256 = $rootHash }
    }.GetNewClosure()
    # Capture exact helper implementations so closures do not depend on name lookup.
    $reserve = {
        param($slot)
        & $pathCheck $output
        if (Test-Path -LiteralPath $output) { throw 'DIAGNOSTIC_ALREADY_ATTEMPTED' }
        if (-not (Test-Path -LiteralPath (Split-Path $output -Parent) -PathType Container)) { throw 'LOCAL_PARENT_MISSING' }
        $null = New-Item -ItemType Directory -Path $output -ErrorAction Stop
        $slot.Created = $true; $slot.Root = $output
        foreach ($area in @('pre-query', 'error', 'outcome')) { $null = New-Item -ItemType Directory -Path (Join-Path $output $area) -ErrorAction Stop }
        return $true
    }.GetNewClosure()
    $before = {
        param($reservation, $context, $packet, $id, $now)
        . ([scriptblock]::Create($safeCode.Text))
        $directory = Join-Path $reservation.Root 'pre-query'
        $admission = [ordered]@{ Format = 'rigarus-cim-onequery-admission-v1'; Plan = $packet['plan']; OwnerComment = $id; SourceCommit = $packet['source_commit']; CollectorSHA256 = $packet['collector_sha256']; SafeSHA256 = $packet['safe_evidence_sha256']; SourceRootSHA256 = $packet['source_root_sha256']; CimCmdletSHA256 = $context.CimCmdletSHA256; DiagnosticUtc = $now.ToString('o'); Class = 'Win32_Process'; Filter = "Name='Rigarus.Sidecar.exe'"; OperationTimeoutSec = 5; Scope = 'DIAGNOSTIC_ONLY_NOT_DEDUP' }
        Write-CimEvidenceNew $directory 'minimum.json' (ConvertTo-Json -InputObject $admission -Depth 8)
        $fields = Get-CimEvidenceContext $context
        Write-CimEvidenceNew $directory 'context.txt' (ConvertTo-CimEvidenceLines $fields)
        Write-CimEvidenceNew $directory 'context.json' (ConvertTo-Json -InputObject $fields -Depth 8)
        return $true
    }.GetNewClosure()
    $saveError = {
        param($reservation, $original, $context)
        . ([scriptblock]::Create($safeCode.Text))
        $directory = Join-Path $reservation.Root 'error'
        $implementation = ${function:Write-CimEvidenceNew}
        $writer = { param($name, $text) & $implementation -Directory $directory -Name $name -Text $text }.GetNewClosure()
        return Save-CimErrorEvidence -Record $original -Context $context -FailureStage 'CimQuery' -WriteNew $writer
    }.GetNewClosure()
    $outcome = {
        param($reservation, $state)
        . ([scriptblock]::Create($safeCode.Text))
        Write-CimEvidenceNew (Join-Path $reservation.Root 'outcome') 'minimum.json' (ConvertTo-Json -InputObject $state -Depth 16)
        return $true
    }.GetNewClosure()
    $cleanup = { $complete = $true; foreach ($pin in $pins.Values) { try { $pin.Stream.Dispose() } catch { $complete = $false } }; return $complete }.GetNewClosure()
    return [ordered]@{ Now = { [DateTimeOffset]::UtcNow }; ReadApproval = { param($id,$approvalPhase) Get-CimOnceLiveApproval -Id $id -ApprovalPhase $approvalPhase }; VerifySource = $sourceLoader; Observe = ${function:Get-CimOnceOwnContext}; Reserve = $reserve; SaveBefore = $before; Query = ${function:Invoke-CimOnceFixedQuery}; SaveError = $saveError; SaveOutcome = $outcome; Cleanup = $cleanup }
}

if ($MyInvocation.InvocationName -eq '.') { return }
if (-not $ExecuteOnce -or [string]::IsNullOrWhiteSpace($OwnerApprovalId)) { throw 'NEW_INDEPENDENT_CIM_OWNER_APPROVAL_REQUIRED' }
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
$adapters = New-CimOnceRealAdapters -CollectorPath $PSCommandPath
$result = Invoke-CimOnceCore -Admit -ApprovalId $OwnerApprovalId -Adapters $adapters
$result | ConvertTo-Json -Depth 16
if ($result.Status -notin @('Captured', 'CimFailureCaptured')) { exit 1 }
