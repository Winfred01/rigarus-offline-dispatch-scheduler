$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
. (Join-Path $PSScriptRoot 'SafeEvidence.ps1')
# Metadata/type loading only. No CimSession, provider, query or native observation.
Import-Module CimCmdlets -ErrorAction Stop
$script:cases = [Collections.Generic.List[object]]::new()
$script:forbiddenCalls = 0
function Get-CimInstance { $script:forbiddenCalls++; throw 'REAL_QUERY_FORBIDDEN' }
function Start-Process { $script:forbiddenCalls++; throw 'CHILD_FORBIDDEN' }
function Check { param([bool]$Condition, [string]$Message = 'Assertion'); if (-not $Condition) { throw $Message } }
function Case {
    param([string]$Name, [scriptblock]$Body)
    try { & $Body; $script:cases.Add([pscustomobject]@{ Name = $Name; Result = 'PASS' }) }
    catch { $script:cases.Add([pscustomobject]@{ Name = $Name; Result = 'FAIL'; Error = $_.Exception.Message; Line = $_.InvocationInfo.ScriptLineNumber }) }
}
function New-SyntheticRecord {
    $e = [Microsoft.Management.Infrastructure.CimException]::new('Synthetic access failure')
    $e.Data[1] = 'integer'
    $e.Data['1'] = 'string'
    $e.Data[[DayOfWeek]::Monday] = 'enum'
    $e.Data[$true] = 'bool'
    return [Management.Automation.ErrorRecord]::new($e, 'Synthetic.CIM.Error', [Management.Automation.ErrorCategory]::PermissionDenied, $null)
}
function New-FakeSink {
    param([string]$FailName = '', [switch]$AlwaysFail)
    $files = [Collections.Generic.Dictionary[string, string]]::new()
    $order = [Collections.Generic.List[string]]::new()
    $writer = {
        param($Name, $Text)
        $order.Add($Name)
        if ($AlwaysFail -or $Name -ceq $FailName) { throw [IO.IOException]::new('Synthetic write failure') }
        if ($files.ContainsKey($Name)) { throw [IO.IOException]::new('Synthetic CreateNew collision') }
        $files.Add($Name, $Text)
    }.GetNewClosure()
    return [pscustomobject]@{ Files = $files; Order = $order; Write = $writer }
}
function Save-Fake {
    param($Sink, $Record = (New-SyntheticRecord), $Json, $CliXml)
    $argsMap = @{ Record = $Record; Context = @{ HostName = 'SyntheticHost'; PowerShellVersion = '7.test'; IsAdministrator = $false; IntegrityLevel = 'SyntheticMedium'; SessionId = 77; Token = 'PRIVATE'; UserName = 'PRIVATE' }; FailureStage = 'OriginalCimQuery'; WriteNew = $Sink.Write }
    if ($null -ne $Json) { $argsMap.Json = $Json }
    if ($null -ne $CliXml) { $argsMap.CliXml = $CliXml }
    return Save-CimErrorEvidence @argsMap
}

Case 'synthetic CimException and ErrorRecord only' {
    $r = New-SyntheticRecord
    Check ($r.Exception -is [Microsoft.Management.Infrastructure.CimException])
    Check ($r -is [Management.Automation.ErrorRecord])
}
Case 'integer and string keys never collide' {
    $d = [Collections.Specialized.OrderedDictionary]::new(); $d.Add(1, 'A'); $d.Add('1', 'B')
    $g = ConvertTo-CimEvidenceGraph $d
    Check ($g.Root.Entries.Count -eq 2)
    Check ($g.Root.Entries[0].Key.Type -eq 'System.Int32')
    Check ($g.Root.Entries[1].Key.Type -eq 'System.String')
    Check ($g.Root.Entries[0].Value.Representation -ceq 'A')
    Check ($g.Root.Entries[1].Value.Representation -ceq 'B')
}
Case 'enum key retains type and numeric value' {
    $g = ConvertTo-CimEvidenceGraph @{ ([DayOfWeek]::Monday) = 'A'; Monday = 'B' }
    $enum = @($g.Root.Entries | Where-Object { $_.Key.Kind -eq 'Enum' })
    Check ($enum.Count -eq 1); Check ($enum[0].Key.Numeric -ceq '1')
}
Case 'Boolean and string keys separate' {
    $d = [Collections.Specialized.OrderedDictionary]::new(); $d.Add($true, 1); $d.Add('True', 2)
    $g = ConvertTo-CimEvidenceGraph $d
    Check ($g.Root.Entries[0].Key.Kind -eq 'Boolean'); Check ($g.Root.Entries[1].Key.Kind -eq 'Text')
}
Case 'opaque object key not stringified' {
    $d = [Collections.Specialized.OrderedDictionary]::new(); $d.Add([version]'1.0', 1); $d.Add('1.0', 2)
    $g = ConvertTo-CimEvidenceGraph $d
    Check ($g.Root.Entries[0].Key.Type -eq 'System.Version')
    Check ($g.Root.Entries[0].Key.Representation -ceq '[OpaqueObject]')
    Check ($g.Root.Entries[1].Key.Representation -ceq '1.0')
}
Case 'nested dictionaries and arrays serialize' {
    $g = ConvertTo-CimEvidenceGraph @{ Outer = @(@{ 2 = 'x' }, @('nested', 4)) }
    $j = ConvertTo-Json -InputObject $g -Depth 64 -Compress
    Check ($j.Contains('Dictionary') -and $j.Contains('Array') -and $j.Contains('nested'))
}
Case 'self dictionary cycle becomes reference' {
    $d = @{}; $d.Self = $d
    $g = ConvertTo-CimEvidenceGraph $d
    Check ($g.Root.Entries[0].Value.Kind -eq 'Reference'); Check ($g.Root.Entries[0].Value.Id -eq 0)
}
Case 'array cycle becomes reference' {
    $a = [Collections.ArrayList]::new(); $null = $a.Add($a)
    $g = ConvertTo-CimEvidenceGraph $a
    Check ($g.Root.Items[0].Kind -eq 'Reference')
}
Case 'depth is bounded' {
    $d = @{}; $p = $d; for ($i = 0; $i -lt 50; $i++) { $p.Next = @{}; $p = $p.Next }
    $g = ConvertTo-CimEvidenceGraph $d
    Check ($g.Issues -contains 'TraversalLimit'); Check ($g.Nodes -le 256)
}
Case 'entry budget explicit' {
    $g = ConvertTo-CimEvidenceGraph (0..100)
    Check ($g.Root.Items.Count -eq 24); Check ($g.Issues -contains 'EntryLimit')
}
Case 'node budget explicit' {
    $a = @(); for ($i = 0; $i -lt 24; $i++) { $a += ,(0..23) }
    $g = ConvertTo-CimEvidenceGraph $a
    Check ($g.Nodes -le 256); Check ($g.Issues -contains 'EntryLimit')
}
Case 'text bounded' {
    $g = ConvertTo-CimEvidenceGraph ('x' * 100000)
    Check ($g.Root.Representation.Length -le 523); Check ($g.Issues -contains 'TextFilteredOrLimited')
}
Case 'invalid Unicode explicit rejection marker' {
    $g = ConvertTo-CimEvidenceGraph ([string][char]0xd800)
    Check ($g.Root.Representation -ceq '[InvalidUnicode]')
}
Case 'null and empty arrays preserved' {
    Check ((ConvertTo-CimEvidenceGraph $null).Root.Kind -eq 'Null')
    Check ((ConvertTo-CimEvidenceGraph @()).Root.Items.Count -eq 0)
}
Case 'sensitive fields are not traversed' {
    $g = ConvertTo-CimEvidenceGraph @{ Token = @{ Dangerous = 'TOPSECRET' }; Password = 'PASSWORD'; Username = 'PERSON'; Handle = 999; Payload = 'CUSTOMER' }
    $j = ConvertTo-Json -InputObject $g -Depth 64 -Compress
    Check (-not ($j -cmatch 'TOPSECRET|"Representation":"PASSWORD"|PERSON|CUSTOMER|999'))
    Check (@($g.Root.Entries | Where-Object { $_.Value.Kind -eq 'Redacted' }).Count -eq 5)
}
Case 'path and credential filtering' {
    $text = Protect-CimEvidenceText 'at C:\Users\Synthetic\evidence.txt'
    Check ($text -ceq 'at [LocalPath]')
    Check ((Protect-CimEvidenceText 'token=TOPSECRET') -notmatch 'TOPSECRET')
    Check ((Protect-CimEvidenceText 'Bearer PRIVATE') -notmatch 'PRIVATE')
    Check ((Protect-CimEvidenceText '/home/synthetic/private') -ceq '[LocalPath]')
}
Case 'script getters never invoked during Data traversal' {
    $o = [pscustomobject]@{ Safe = 1 }; $o | Add-Member ScriptProperty Fails { throw 'GETTER_INVOKED' }
    $g = ConvertTo-CimEvidenceGraph $o
    Check ($g.Issues -contains 'GetterNotRead')
    Check ((ConvertTo-Json -InputObject $g -Depth 64) -notmatch 'GETTER_INVOKED')
}
Case 'exception property getter failure explicit' {
    $o = [pscustomobject]@{}; $o | Add-Member ScriptProperty Message { throw 'Synthetic getter fault' }
    Check ((Get-CimEvidenceProperty $o Message).State -eq 'Unreadable')
}
Case 'throwing CLR getter is not confused with absent property' {
    $stream = [IO.MemoryStream]::new(); $stream.Dispose()
    Check ((Get-CimEvidenceProperty $stream Position).State -eq 'Unreadable')
    Check ((Get-CimEvidenceProperty $stream AbsentProperty).State -eq 'NotObserved')
}
Case 'unreadable critical fields do not abort persistence' {
    $e = [pscustomobject]@{}; $e | Add-Member ScriptProperty Message { throw 'Synthetic' }
    $r = [pscustomobject]@{ Exception = $e; FullyQualifiedErrorId = 'Synthetic' }
    $s = New-FakeSink; $v = Save-Fake $s $r
    Check ($v.Critical.Message -eq 'Unreadable'); Check ($s.Files.ContainsKey('minimum.txt'))
}
Case 'absent HRESULT and native code never invented' {
    $r = [pscustomobject]@{ Exception = [pscustomobject]@{ Message = 'Synthetic' } }
    $c = Get-CimEvidenceCritical $r 'Synthetic'
    Check ($c.HResult -eq 'NotObserved'); Check ($c.NativeErrorCode -eq 'NotObserved'); Check ($c.HResultHex -eq 'NotObserved')
}
Case 'actual HRESULT independently formatted' {
    $c = Get-CimEvidenceCritical (New-SyntheticRecord) 'Synthetic'
    Check ($c.HResult -is [long]); Check ($c.HResultHex -match '^0x[0-9A-F]{8}$')
}
Case 'actual supplied native enum not replaced by guessed error code' {
    $r = [pscustomobject]@{ Exception = [pscustomobject]@{ HResult = [int]-2147024891; NativeErrorCode = [DayOfWeek]::Friday } }
    $c = Get-CimEvidenceCritical $r 'Synthetic'
    Check ($c.HResultHex -ceq '0x80070005'); Check ($c.NativeErrorCode -eq 5)
}
Case 'non-numeric native code rejected' {
    $r = [pscustomobject]@{ Exception = [pscustomobject]@{ HResult = '0x80070005'; NativeErrorCode = 'not-a-code' } }
    $c = Get-CimEvidenceCritical $r 'Synthetic'
    Check ($c.HResult -eq 'UnsupportedType'); Check ($c.NativeErrorCode -eq 'UnsupportedType')
}
Case 'critical and context save precedes JSON' {
    $s = New-FakeSink
    $files = $s.Files
    $json = { param($v) if (-not ($files.ContainsKey('minimum.txt') -and $files.ContainsKey('context.txt'))) { throw 'NOT_SAVED_FIRST' }; ConvertTo-Json -InputObject $v -Depth 64 -Compress }.GetNewClosure()
    $v = Save-Fake $s -Json $json
    Check ($v.Persistence -eq 'SavedWithinPolicy'); Check ($s.Order[0] -eq 'minimum.txt'); Check ($s.Order[1] -eq 'context.txt')
}
Case 'synthetic CimException Data now saves in JSON and CLI XML' {
    $s = New-FakeSink; $v = Save-Fake $s
    Check ($v.Persistence -eq 'SavedWithinPolicy')
    Check ($s.Files.Count -eq 7)
    $j = ConvertFrom-Json -InputObject $s.Files['details.json'] -Depth 64
    Check ($j.Format -eq 'rigarus-cim-typed-graph-v2')
    $null = [xml]$s.Files['details.clixml']
    Check ($v.Critical.ExceptionType -eq 'Microsoft.Management.Infrastructure.CimException')
}
Case 'main JSON failure leaves independent fields and XML' {
    $s = New-FakeSink
    $json = { param($v) if ($v.Format -eq 'rigarus-cim-typed-graph-v2') { throw 'Synthetic deep JSON failure' }; ConvertTo-Json -InputObject $v -Depth 64 -Compress }
    $v = Save-Fake $s -Json $json
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.ContainsKey('minimum.json')); Check ($s.Files.ContainsKey('context.txt')); Check ($s.Files.ContainsKey('details.clixml'))
    Check ($v.SaveErrors[0].Stage -eq 'details.json'); Check ($v.OriginalFailureStage -eq 'OriginalCimQuery')
}
Case 'all JSON fails scalar fields still saved' {
    $s = New-FakeSink; $v = Save-Fake $s -Json { throw 'Synthetic JSON unavailable' }
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.ContainsKey('minimum.txt')); Check ($s.Files.ContainsKey('context.txt')); Check ($s.Files.ContainsKey('details.clixml'))
    Check ($s.Files['minimum.txt'].Contains('ExceptionType=Microsoft.Management.Infrastructure.CimException'))
}
Case 'CLI XML fails independently' {
    $s = New-FakeSink; $v = Save-Fake $s -CliXml { throw 'Synthetic XML failure' }
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.ContainsKey('details.json')); Check ($s.Files.ContainsKey('minimum.txt'))
    Check ($v.SaveErrors[0].Stage -eq 'details.clixml')
}
Case 'both serializers fail no PASS and primary failure preserved' {
    $s = New-FakeSink; $v = Save-Fake $s -Json { throw 'JSON' } -CliXml { throw 'XML' }
    Check ($v.Persistence -eq 'Incomplete'); Check ($v.SaveErrors.Count -eq 4)
    Check ($v.OriginalFailureStage -eq 'OriginalCimQuery')
    Check ($s.Files['save-status.txt'].Contains('Persistence=Incomplete'))
}
Case 'serialization then status failure preserves both secondary errors' {
    $s = New-FakeSink 'save-status.txt'
    $v = Save-Fake $s -CliXml { throw 'Synthetic XML failure' }
    Check ($v.Persistence -eq 'Incomplete'); Check ($v.SaveErrors.Count -eq 2)
    Check ($v.SaveErrors[0].Stage -eq 'details.clixml'); Check ($v.SaveErrors[1].Stage -eq 'save-status.txt')
    Check ($v.OriginalFailureStage -eq 'OriginalCimQuery')
}
Case 'minimum write fails still attempts all others' {
    $s = New-FakeSink 'minimum.txt'; $v = Save-Fake $s
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.ContainsKey('minimum.json')); Check ($s.Files.ContainsKey('context.txt')); Check ($s.Order.Count -eq 7)
}
Case 'all file writes fail explicitly' {
    $s = New-FakeSink -AlwaysFail; $v = Save-Fake $s
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.Count -eq 0); Check ($v.SaveErrors.Count -eq 7)
}
Case 'status write failure cannot report complete' {
    $s = New-FakeSink 'save-status.txt'; $v = Save-Fake $s
    Check ($v.Persistence -eq 'Incomplete'); Check ($v.Artifacts['save-status.txt'] -eq 'Failed')
}
Case 'existing evidence not overwritten' {
    $s = New-FakeSink; $s.Files.Add('minimum.txt', 'ORIGINAL_EVIDENCE')
    $v = Save-Fake $s
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files['minimum.txt'] -ceq 'ORIGINAL_EVIDENCE')
}
Case 'same supplied request cannot silently overwrite all saved artifacts' {
    $s = New-FakeSink; $null = Save-Fake $s
    $before = @{}; foreach ($key in $s.Files.Keys) { $before[$key] = $s.Files[$key] }
    $v = Save-Fake $s
    Check ($v.Persistence -eq 'Incomplete'); Check ($v.SaveErrors.Count -eq 7)
    foreach ($key in $before.Keys) { Check ($before[$key] -ceq $s.Files[$key]) }
}
Case 'serializers cannot exceed byte limit' {
    $s = New-FakeSink; $v = Save-Fake $s -Json { 'x' * 65537 }
    Check ($v.Persistence -eq 'Incomplete'); Check (-not $s.Files.ContainsKey('details.json')); Check ($s.Files.ContainsKey('minimum.txt'))
}
Case 'serializer non-string rejected' {
    $s = New-FakeSink; $v = Save-Fake $s -Json { @{ Invalid = 'ObjectInsteadOfText' } }
    Check ($v.Persistence -eq 'Incomplete'); Check (-not $s.Files.ContainsKey('minimum.json'))
}
Case 'malformed JSON output rejected but minimum survives' {
    $s = New-FakeSink; $v = Save-Fake $s -Json { '{broken' }
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.ContainsKey('minimum.txt')); Check (-not $s.Files.ContainsKey('details.json'))
}
Case 'malformed CLI XML output rejected but minimum survives' {
    $s = New-FakeSink; $v = Save-Fake $s -CliXml { '<broken' }
    Check ($v.Persistence -eq 'Incomplete'); Check ($s.Files.ContainsKey('minimum.txt')); Check (-not $s.Files.ContainsKey('details.clixml'))
}
Case 'CLI XML external entity rejected without file or network access' {
    $s = New-FakeSink; $v = Save-Fake $s -CliXml { '<!DOCTYPE x [<!ENTITY e SYSTEM "file:///not-opened">]><x>&e;</x>' }
    Check ($v.Persistence -eq 'Incomplete'); Check (-not $s.Files.ContainsKey('details.clixml'))
}
Case 'invalid Unicode serializer output rejected' {
    $s = New-FakeSink; $v = Save-Fake $s -CliXml { [string][char]0xd800 }
    Check ($v.Persistence -eq 'Incomplete'); Check ($v.Artifacts['details.clixml'] -eq 'Failed')
}
Case 'Host and non-sensitive Token whitelist independent' {
    $s = New-FakeSink; $v = Save-Fake $s
    Check ($s.Files['context.txt'].Contains('HostName=SyntheticHost'))
    Check ($s.Files['context.txt'].Contains('IsAdministrator=False'))
    Check ($s.Files['context.txt'] -notmatch 'PRIVATE|UserName=|Token=')
    Check ($s.Files['context.txt'].Contains('LanguageMode=NotObserved'))
    Check ($v.ObservationQualification -eq 'NotInferred')
}
Case 'absent context not replaced by current host' {
    $c = Get-CimEvidenceContext $null
    Check ($c.PowerShellVersion -eq 'NotObserved'); Check ($c.IsAdministrator -eq 'NotObserved')
}
Case 'previous observer field names and native Token metadata preserved independently' {
    $snapshot = @{ PSVersion = '7.synthetic'; Administrator = $false; Process64 = $true; NativeToken = @{ Elevation = [pscustomobject]@{ Observed = $true; Value = 0; Class = 20 }; Integrity = [pscustomobject]@{ Observed = $false; NativeError = 24; Stage = 'SyntheticTokenSize' } } }
    $c = Get-CimEvidenceContext $snapshot
    Check ($c.PowerShellVersion -ceq '7.synthetic'); Check ($c.IsAdministrator -ceq $false); Check ($c.Process64 -ceq $true)
    Check ($c['NativeToken.Elevation.Observed'] -ceq $true); Check ($c['NativeToken.Elevation.Value'] -eq 0)
    Check ($c['NativeToken.Integrity.NativeError'] -eq 24); Check ($c['NativeToken.Integrity.Observed'] -ceq $false)
    Check ($c['NativeToken.Integrity.Rid'] -eq 'NotObserved')
}
Case 'saved fields independently match original synthetic error' {
    $s = New-FakeSink; $v = Save-Fake $s
    $c = ConvertFrom-Json -InputObject $s.Files['minimum.json']
    Check ($c.FullyQualifiedErrorId -eq 'Synthetic.CIM.Error'); Check ($c.Message -eq 'Synthetic access failure'); Check ($c.Category -eq 'PermissionDenied')
    Check ($c.HResultHex -eq $v.Critical.HResultHex)
}
Case 'typed Data keys survive JSON roundtrip without key coercion' {
    $r = New-SyntheticRecord
    $g = ConvertTo-CimEvidenceGraph $r.Exception.Data
    $back = ConvertFrom-Json -InputObject (ConvertTo-Json -InputObject $g -Depth 64 -Compress) -Depth 64
    Check ($back.Root.Entries.Count -eq 4)
    $int = @($back.Root.Entries | Where-Object { $_.Key.Type -eq 'System.Int32' })
    $str = @($back.Root.Entries | Where-Object { $_.Key.Type -eq 'System.String' })
    Check ($int[0].Value.Representation -ceq 'integer'); Check ($str[0].Value.Representation -ceq 'string')
}
Case 'CLI XML sanitized graph also retains typed key entries' {
    $g = ConvertTo-CimEvidenceGraph (New-SyntheticRecord).Exception.Data
    $back = [Management.Automation.PSSerializer]::Deserialize([Management.Automation.PSSerializer]::Serialize($g, 64))
    Check ($back.Root.Entries.Count -eq 4)
    Check (@($back.Root.Entries | Where-Object { $_.Key.Kind -eq 'Boolean' }).Count -eq 1)
}
Case 'no original record mutation' {
    $r = New-SyntheticRecord; $count = $r.Exception.Data.Count; $s = New-FakeSink; $null = Save-Fake $s $r
    Check ($r.Exception.Data.Count -eq $count); Check ($r.Exception.Data[1] -eq 'integer'); Check ($r.Exception.Message -eq 'Synthetic access failure')
}
Case 'partial text filtration explicit and never grants authority' {
    $r = New-SyntheticRecord; $r.Exception.Data['secret'] = 'PRIVATE'; $s = New-FakeSink; $v = Save-Fake $s $r
    Check ($v.ProjectionIssues -contains 'SensitiveFieldRedacted'); Check (-not $v.AuthorizationGranted)
}
Case 'script AST parse and forbidden operations absent' {
    $tokens = $null; $errors = $null
    $ast = [Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'SafeEvidence.ps1'), [ref]$tokens, [ref]$errors)
    Check ($errors.Count -eq 0)
    $bad = @($ast.FindAll({ param($n) $n -is [Management.Automation.Language.CommandAst] -and $n.GetCommandName() -in @('Get-CimInstance', 'Get-Process', 'Start-Process', 'Invoke-CimMethod', 'New-CimSession') }, $true))
    Check ($bad.Count -eq 0)
    $text = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'SafeEvidence.ps1'), [Text.UTF8Encoding]::new($false, $true))
    Check ($text.Contains('[IO.FileMode]::CreateNew'))
    Check ($text.Contains('$stream.Flush($true)'))
    Check ($text.Contains('SequenceEqual[byte]'))
    Check ($text -notmatch 'sqlite|rehearse|ConstructDescriptor|New-Item|WriteFile|CancelSynchronousIo')
}
Case 'no live query or child was called' { Check ($script:forbiddenCalls -eq 0) }

$failures = @($script:cases | Where-Object Result -eq FAIL)
[pscustomobject]@{
    Format = 'rigarus-cim-evidence-fix-pure-tests-v1'
    Tests = $script:cases.Count; PASS = $script:cases.Count - $failures.Count; FAIL = $failures.Count
    Cases = $script:cases.ToArray(); RealCimQueries = $script:forbiddenCalls
    NativeExperiments = 0; SQLite = 0; DDL = 0; Worker = 0; Construct = 0
    PersistenceTest = 'InMemoryFakeFilesystemOnly'
} | ConvertTo-Json -Depth 8
if ($failures.Count) { exit 1 }
