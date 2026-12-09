# Save-only outer diagnostic helper. Dot-sourcing does not collect or write evidence.
function Protect-CimEvidenceText {
    param([AllowEmptyString()][string]$Text, [int]$Limit = 512)
    if ($Text.Length -gt $Limit) { $Text = $Text.Substring(0, $Limit) + '[Truncated]' }
    try { $null = [Text.UTF8Encoding]::new($false, $true).GetBytes($Text) }
    catch { return '[InvalidUnicode]' }
    $Text = $Text -replace '(?i)(?:[a-z]:\\|\\\\)[^\r\n"<>|]*', '[LocalPath]'
    $Text = $Text -replace '(?i)/(?:home|users)/[^\s"<>]+', '[LocalPath]'
    $Text = $Text -replace '(?i)\b(?:bearer\s+\S+|gh[pousr]_[a-z0-9_]+|github_pat_[a-z0-9_]+)', '[Credential]'
    $Text = $Text -replace '(?i)\b(password|secret|token|credential|authorization)\s*[:=]\s*[^\r\n,;]+', '$1=[Redacted]'
    return ($Text -replace '[\x00-\x1f\x7f]', ' ')
}

function Get-CimEvidenceProperty {
    param($Object, [string]$Name)
    try {
        if ($null -eq $Object) { return [pscustomobject]@{ State = 'NotObserved'; Value = $null } }
        $property = $Object.PSObject.Properties[$Name]
        if ($null -eq $property) { return [pscustomobject]@{ State = 'NotObserved'; Value = $null } }
        if ($property.MemberType -eq 'ScriptProperty') { return [pscustomobject]@{ State = 'Unreadable'; Value = $null } }
        # Reflection exposes a throwing CLR getter; the PS adapter can hide it as null.
        $clrProperty = $Object.GetType().GetProperty($Name)
        $value = if ($null -ne $clrProperty) { $clrProperty.GetValue($Object) } else { $property.Value }
        if ($null -eq $value) { return [pscustomobject]@{ State = 'NotObserved'; Value = $null } }
        return [pscustomobject]@{ State = 'Observed'; Value = $value }
    } catch { return [pscustomobject]@{ State = 'Unreadable'; Value = $null } }
}

function ConvertTo-CimEvidenceGraph {
    param($Value)
    $state = @{ Nodes = 0; TextLeft = 8192; Seen = [Collections.Generic.List[object]]::new(); Issues = [Collections.Generic.List[string]]::new() }
    function Visit-CimEvidenceNode {
        param($Item, [int]$Depth)
        if ($state.Nodes -ge 256 -or $Depth -gt 8) {
            $state.Issues.Add('TraversalLimit')
            return [pscustomobject]@{ Kind = 'Limit' }
        }
        $state.Nodes++
        if ($null -eq $Item) { return [pscustomobject]@{ Kind = 'Null' } }
        $type = $Item.GetType().FullName
        if ($Item -is [string] -or $Item -is [char]) {
            $text = Protect-CimEvidenceText ([string]$Item) ([Math]::Min(512, $state.TextLeft))
            $state.TextLeft = [Math]::Max(0, $state.TextLeft - $text.Length)
            if ($text -cne [string]$Item) { $state.Issues.Add('TextFilteredOrLimited') }
            return [pscustomobject]@{ Kind = 'Text'; Type = $type; Representation = $text }
        }
        if ($Item -is [enum]) {
            return [pscustomobject]@{ Kind = 'Enum'; Type = $type; Representation = (Protect-CimEvidenceText $Item.ToString()); Numeric = $Item.ToString('D') }
        }
        if ($Item -is [bool]) { return [pscustomobject]@{ Kind = 'Boolean'; Type = $type; Representation = $Item } }
        if ($Item -is [byte] -or $Item -is [sbyte] -or $Item -is [int16] -or $Item -is [uint16] -or $Item -is [int32] -or $Item -is [uint32] -or $Item -is [int64] -or $Item -is [uint64] -or $Item -is [decimal] -or $Item -is [double] -or $Item -is [single]) {
            return [pscustomobject]@{ Kind = 'Number'; Type = $type; Representation = $Item.ToString([Globalization.CultureInfo]::InvariantCulture) }
        }
        for ($index = 0; $index -lt $state.Seen.Count; $index++) {
            if ([object]::ReferenceEquals($Item, $state.Seen[$index])) { return [pscustomobject]@{ Kind = 'Reference'; Id = $index } }
        }
        $id = $state.Seen.Count
        $state.Seen.Add($Item)
        if ($Item -is [Collections.IDictionary]) {
            $entries = [Collections.Generic.List[object]]::new()
            try {
                $cursor = $Item.GetEnumerator()
                while ($cursor.MoveNext()) {
                    if ($entries.Count -ge 24 -or $state.Nodes -ge 256) { $state.Issues.Add('EntryLimit'); break }
                    $entry = $cursor.Current
                    $key = $entry.Key
                    $keyNode = Visit-CimEvidenceNode $key ($Depth + 1)
                    if ($key -is [string] -and $key -match '(?i)password|secret|token|credential|authorization|payload|username|sid|handle|path') {
                        $valueNode = [pscustomobject]@{ Kind = 'Redacted' }
                        $state.Issues.Add('SensitiveFieldRedacted')
                    } else { $valueNode = Visit-CimEvidenceNode $entry.Value ($Depth + 1) }
                    $entries.Add([pscustomobject]@{ Key = $keyNode; Value = $valueNode })
                }
            } catch { $state.Issues.Add('DictionaryUnreadable') }
            return [pscustomobject]@{ Kind = 'Dictionary'; Type = $type; Id = $id; Entries = $entries.ToArray() }
        }
        if ($Item -is [Collections.IList]) {
            $items = [Collections.Generic.List[object]]::new()
            try {
                for ($i = 0; $i -lt $Item.Count; $i++) {
                    if ($i -ge 24 -or $state.Nodes -ge 256) { $state.Issues.Add('EntryLimit'); break }
                    $items.Add((Visit-CimEvidenceNode $Item[$i] ($Depth + 1)))
                }
            } catch { $state.Issues.Add('ArrayUnreadable') }
            return [pscustomobject]@{ Kind = 'Array'; Type = $type; Id = $id; Items = $items.ToArray() }
        }
        # Only NoteProperties: no arbitrary adapted, script or CLR getters/ToString.
        if ($Item -is [pscustomobject]) {
            $fields = [ordered]@{}
            foreach ($property in $Item.PSObject.Properties) {
                if ($fields.Count -ge 24) { $state.Issues.Add('EntryLimit'); break }
                if ($property.MemberType -eq 'NoteProperty') { $fields[$property.Name] = $property.Value }
                else { $fields[$property.Name] = '[GetterNotRead]'; $state.Issues.Add('GetterNotRead') }
            }
            return Visit-CimEvidenceNode $fields ($Depth + 1)
        }
        $state.Issues.Add('OpaqueObject')
        return [pscustomobject]@{ Kind = 'Opaque'; Type = $type; Id = $id; Representation = '[OpaqueObject]' }
    }
    $root = Visit-CimEvidenceNode $Value 0
    return [pscustomobject]@{ Format = 'rigarus-cim-typed-graph-v2'; Root = $root; Nodes = $state.Nodes; Issues = @($state.Issues | Select-Object -Unique) }
}

function Get-CimEvidenceCritical {
    param($Record, [string]$FailureStage)
    $result = [ordered]@{ Format = 'rigarus-cim-critical-v2'; OriginalFailureStage = (Protect-CimEvidenceText $FailureStage 96) }
    $exception = Get-CimEvidenceProperty $Record 'Exception'
    $result.ExceptionType = if ($exception.State -eq 'Observed') { $exception.Value.GetType().FullName } else { $exception.State }
    foreach ($pair in @(@('Message', $exception.Value, 'Message'), @('FullyQualifiedErrorId', $Record, 'FullyQualifiedErrorId'), @('Category', $Record, 'CategoryInfo'))) {
        $p = Get-CimEvidenceProperty $pair[1] $pair[2]
        if ($p.State -ne 'Observed') { $result[$pair[0]] = $p.State }
        elseif ($p.Value -is [Management.Automation.ErrorCategoryInfo]) { $result[$pair[0]] = $p.Value.Category.ToString() }
        elseif ($p.Value -is [string]) { $result[$pair[0]] = Protect-CimEvidenceText $p.Value }
        else { $result[$pair[0]] = 'UnsupportedType' }
    }
    foreach ($name in @('HResult', 'NativeErrorCode')) {
        $p = Get-CimEvidenceProperty $exception.Value $name
        $result[$name] = if ($p.State -eq 'Observed' -and ($p.Value -is [int] -or $p.Value -is [uint32] -or $p.Value -is [enum])) { [long]$p.Value } else { $p.State -replace '^Observed$', 'UnsupportedType' }
    }
    $result.HResultHex = if ($result.HResult -is [long]) { '0x{0:X8}' -f ($result.HResult -band 0xffffffffL) } else { 'NotObserved' }
    return $result
}

function Get-CimEvidenceContext {
    param($Context)
    $result = [ordered]@{ Format = 'rigarus-cim-context-v2'; Source = 'SuppliedSnapshotNotRecollected' }
    function Read-CimContextValue {
        param($Snapshot, [string]$Key)
        if ($Snapshot -is [Collections.IDictionary]) {
            # Enumerate exact string keys; do not invoke a generic int indexer.
            $scanned = 0
            foreach ($entry in $Snapshot.GetEnumerator()) {
                if ($scanned++ -ge 128) { throw 'CONTEXT_ENTRY_LIMIT' }
                if ($entry.Key -is [string] -and $entry.Key -ceq $Key) { return ,$entry.Value }
            }
            return $null
        }
        return (Get-CimEvidenceProperty $Snapshot $Key).Value
    }
    foreach ($key in @('HostName', 'PowerShellVersion', 'PSEdition', 'Platform', 'OSBuild', 'ProcessArchitecture', 'Process64', 'LanguageMode', 'PermissionProfile', 'SessionId', 'IsAdministrator', 'Elevated', 'IntegrityLevel', 'TokenType', 'ImpersonationLevel', 'TokenObservation', 'IsSystem', 'IsGuest', 'AuthenticationType', 'TokenHandleValid', 'UserSidPresent', 'GroupCount', 'NetworkDisabledFlag', 'SandboxPackageFamilyPresent', 'EffectiveSandboxBackend', 'RequestedToolExecutionContext', 'RunspaceConnection')) {
        $value = $null
        try {
            $value = Read-CimContextValue $Context $key
            # Explicit aliases for the previous outer observer's actual schema.
            if ($null -eq $value -and $key -ceq 'PowerShellVersion') { $value = Read-CimContextValue $Context 'PSVersion' }
            if ($null -eq $value -and $key -ceq 'IsAdministrator') { $value = Read-CimContextValue $Context 'Administrator' }
        } catch { $value = $null }
        $result[$key] = if ($null -eq $value) { 'NotObserved' } elseif ($value -is [string]) { Protect-CimEvidenceText $value 128 } elseif ($value -is [bool] -or $value -is [int]) { $value } else { 'UnsupportedType' }
    }
    # Flatten only the known non-sensitive native scalar result schema; no Handle/SID.
    $native = $null
    try { $native = Read-CimContextValue $Context 'NativeToken' } catch { }
    foreach ($kind in @('IsAppContainer', 'Elevation', 'ElevationType', 'Session', 'Integrity')) {
        $item = $null
        try { $item = Read-CimContextValue $native $kind } catch { }
        foreach ($field in @('Observed', 'Value', 'Rid', 'NativeError', 'Stage', 'Class', 'ReturnedLength')) {
            $value = $null
            try { $value = Read-CimContextValue $item $field } catch { }
            $result["NativeToken.$kind.$field"] = if ($null -eq $value) { 'NotObserved' } elseif ($value -is [bool] -or $value -is [int]) { $value } elseif ($field -ceq 'Stage' -and $value -is [string]) { Protect-CimEvidenceText $value 96 } else { 'UnsupportedType' }
        }
    }
    return $result
}

function ConvertTo-CimEvidenceLines {
    param([Collections.IDictionary]$Fields)
    return (($Fields.Keys | ForEach-Object { '{0}={1}' -f $_, $Fields[$_] }) -join "`n")
}

function Write-CimEvidenceNew {
    param([string]$Directory, [string]$Name, [string]$Text)
    if ($Name -notin @('minimum.txt', 'context.txt', 'minimum.json', 'context.json', 'details.json', 'details.clixml', 'save-status.txt')) { throw 'EVIDENCE_NAME' }
    # No directory creation here. Existing artifacts are never replaced or retried.
    $bytes = [Text.UTF8Encoding]::new($false, $true).GetBytes($Text)
    if ($bytes.Length -gt 65536) { throw 'EVIDENCE_SIZE' }
    $path = Join-Path $Directory $Name
    $stream = [IO.File]::Open($path, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
    try { $stream.Write($bytes, 0, $bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
    $back = [IO.File]::ReadAllBytes($path)
    if (-not [Linq.Enumerable]::SequenceEqual[byte]($bytes, $back)) { throw 'EVIDENCE_READBACK' }
    $null = [Text.UTF8Encoding]::new($false, $true).GetString($back)
}

function Save-CimErrorEvidence {
    param(
        $Record, $Context, [string]$FailureStage,
        [Parameter(Mandatory)][scriptblock]$WriteNew,
        [scriptblock]$Json = { param($Value) ConvertTo-Json -InputObject $Value -Depth 64 -Compress -ErrorAction Stop },
        [scriptblock]$CliXml = { param($Value) [Management.Automation.PSSerializer]::Serialize($Value, 64) }
    )
    $errors = [Collections.Generic.List[object]]::new()
    $artifacts = [ordered]@{}
    $critical = Get-CimEvidenceCritical $Record $FailureStage
    $contextFields = Get-CimEvidenceContext $Context
    function Save-CimArtifact {
        param([string]$Name, [scriptblock]$Produce)
        try {
            $text = & $Produce
            if ($text -isnot [string]) { throw 'SERIALIZER_NOT_STRING' }
            $bytes = [Text.UTF8Encoding]::new($false, $true).GetBytes($text)
            if ($bytes.Length -gt 65536) { throw 'EVIDENCE_SIZE' }
            if ($Name.EndsWith('.json')) { $null = ConvertFrom-Json -InputObject $text -Depth 64 -ErrorAction Stop }
            if ($Name.EndsWith('.clixml')) {
                $settings = [Xml.XmlReaderSettings]::new()
                $settings.DtdProcessing = [Xml.DtdProcessing]::Prohibit
                $settings.XmlResolver = $null
                $settings.MaxCharactersInDocument = 65536
                $inputText = [IO.StringReader]::new($text)
                $reader = $null
                try { $reader = [Xml.XmlReader]::Create($inputText, $settings); while ($reader.Read()) { } }
                finally { if ($null -ne $reader) { $reader.Dispose() }; $inputText.Dispose() }
            }
            # Writer contract: exclusive create, sync, close and exact readback.
            $null = & $WriteNew $Name $text
            $artifacts[$Name] = 'Saved'
        } catch {
            $artifacts[$Name] = 'Failed'
            $errors.Add([pscustomobject]@{ Stage = $Name; Type = $_.Exception.GetType().FullName })
        }
    }
    # Critical scalar artifacts survive failure of deep graph/JSON/CLI serializers.
    Save-CimArtifact 'minimum.txt' { ConvertTo-CimEvidenceLines $critical }
    Save-CimArtifact 'context.txt' { ConvertTo-CimEvidenceLines $contextFields }
    Save-CimArtifact 'minimum.json' { & $Json $critical }
    Save-CimArtifact 'context.json' { & $Json $contextFields }
    $graph = $null
    try {
        $exception = (Get-CimEvidenceProperty $Record 'Exception').Value
        $detail = [ordered]@{ Critical = $critical; Context = $contextFields }
        foreach ($name in @('Data', 'InnerException', 'StackTrace', 'StatusCode', 'ErrorCode')) {
            $p = Get-CimEvidenceProperty $exception $name
            $detail[$name] = if ($p.State -eq 'Observed') { $p.Value } else { $p.State }
        }
        $graph = ConvertTo-CimEvidenceGraph $detail
    } catch { $errors.Add([pscustomobject]@{ Stage = 'DetailedProjection'; Type = $_.Exception.GetType().FullName }) }
    if ($null -ne $graph) {
        Save-CimArtifact 'details.json' { & $Json $graph }
        Save-CimArtifact 'details.clixml' { & $CliXml $graph }
    }
    $status = [ordered]@{ OriginalFailureStage = $critical.OriginalFailureStage; Persistence = $(if ($errors.Count) { 'Incomplete' } else { 'SavedWithinPolicy' }); Projection = 'SanitizedBoundedNotLossless'; ObservationQualification = 'NotInferred' }
    foreach ($key in $artifacts.Keys) { $status[$key] = $artifacts[$key] }
    for ($i = 0; $i -lt $errors.Count; $i++) { $status["SaveError$i"] = $errors[$i].Stage + ':' + $errors[$i].Type }
    Save-CimArtifact 'save-status.txt' { ConvertTo-CimEvidenceLines $status }
    return [pscustomobject]@{
        Persistence = $(if ($errors.Count) { 'Incomplete' } else { 'SavedWithinPolicy' })
        OriginalFailureStage = $critical.OriginalFailureStage; Critical = $critical
        Artifacts = $artifacts; SaveErrors = $errors.ToArray()
        ProjectionIssues = $(if ($null -ne $graph) { $graph.Issues } else { @('ProjectionFailed') })
        ObservationQualification = 'NotInferred'; AuthorizationGranted = $false
    }
}
