#requires -Version 7.0
# Pure synthetic memory tests only. No Guard, record I/O, Pipe, process or SQL.
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'ExperimentAReleaseReadback.ps1')

$script:caseCount = 0
function Test-Case([string]$Name, [scriptblock]$Body) {
    & $Body
    $script:caseCount++
    Write-Output "PASS $Name"
}
function Require($Condition) {
    if (-not $Condition) { throw 'Synthetic assertion failed' }
}
function Expect-Refusal([scriptblock]$Body, [string]$Code) {
    $caught = $false
    try { $null = & $Body }
    catch {
        if ($_.Exception.Message -cne $Code) { throw }
        $caught = $true
    }
    Require $caught
}
function Bytes([string]$Text) { return ,([Text.UTF8Encoding]::new($false, $true).GetBytes($Text)) }
function Json-Bytes($Value) { return ,(Bytes ($Value | ConvertTo-Json -Compress -Depth 10)) }
function Fixture {
    return [ordered]@{
        format = 'rigarus-a-run-release-v1'
        plan = 'A-FULLPIPE-ONCE-31e6d76-v1'
        owner_run_comment = '9999999999'
        freeze_sha256 = ('a' * 64)
        not_before = '2030-01-02T03:04:05Z'
        expires_at = '2030-01-02T03:14:05Z'
    }
}
$valid = Json-Bytes (Fixture)

Test-Case 'Exact bytes verify without granting native permission' {
    $result = Assert-ExperimentAReleaseReadback $valid $valid
    Require ($result.ReadbackVerified -and -not $result.NativeRunAuthorized -and $result.FieldCount -eq 6)
}
Test-Case 'UTC timestamps remain exact System.String values' {
    $fields = Get-ExperimentAReleaseStringFields $valid
    Require ($fields['not_before'] -is [string] -and $fields['not_before'] -ceq '2030-01-02T03:04:05Z')
    Require ($fields['expires_at'] -is [string] -and $fields['expires_at'] -ceq '2030-01-02T03:14:05Z')
}
Test-Case 'Old PowerShell type check reproduces the reported rejection' {
    # Use the actual old conversion on the audited PowerShell 7.6 environment.
    # This regression must not manufacture the DateTime after parsing.
    $legacy = ([Text.Encoding]::UTF8.GetString($valid)) | ConvertFrom-Json -AsHashtable
    Require ($legacy['not_before'] -is [DateTime] -and $legacy['expires_at'] -is [DateTime])
    $null = Assert-ExperimentAReleaseReadback $valid $valid
}
Test-Case 'JSON strings that look like booleans and numbers stay strings' {
    $f = Fixture; $f.owner_run_comment = '00123'; $f.freeze_sha256 = 'true'
    $fields = Get-ExperimentAReleaseStringFields (Json-Bytes $f)
    Require ($fields['owner_run_comment'] -ceq '00123' -and $fields['freeze_sha256'] -ceq 'true')
    # Static readback is not ID/hash validation; the frozen validator still refuses these.
}
foreach ($field in @('format', 'plan', 'owner_run_comment', 'freeze_sha256', 'not_before', 'expires_at')) {
    Test-Case "Missing field $field refuses" {
        $f = Fixture; $f.Remove($field)
        Expect-Refusal { Get-ExperimentAReleaseStringFields (Json-Bytes $f) } 'A_READBACK_FIELDS'
    }
}
foreach ($value in @($null, 123, $true, @('nested'), @{ nested = 'value' })) {
    Test-Case 'Non-string JSON value refuses' {
        $f = Fixture; $f.not_before = $value
        Expect-Refusal { Get-ExperimentAReleaseStringFields (Json-Bytes $f) } 'A_READBACK_STRING'
    }
}
Test-Case 'Unknown field refuses' {
    $f = Fixture; $f['extra'] = 'value'
    Expect-Refusal { Get-ExperimentAReleaseStringFields (Json-Bytes $f) } 'A_READBACK_FIELDS'
}
Test-Case 'Case-altered key refuses' {
    $f = Fixture; $f.Remove('plan'); $f['Plan'] = 'A-FULLPIPE-ONCE-31e6d76-v1'
    Expect-Refusal { Get-ExperimentAReleaseStringFields (Json-Bytes $f) } 'A_READBACK_FIELDS'
}
Test-Case 'Duplicate key refuses before dictionary collapse' {
    $raw = Bytes (([Text.Encoding]::UTF8.GetString($valid)).Replace('{', '{"plan":"duplicate",'))
    Expect-Refusal { Get-ExperimentAReleaseStringFields $raw } 'A_READBACK_DUPLICATE'
}
Test-Case 'Escaped duplicate key refuses' {
    $raw = Bytes (([Text.Encoding]::UTF8.GetString($valid)).Replace('{', '{"pl\u0061n":"duplicate",'))
    Expect-Refusal { Get-ExperimentAReleaseStringFields $raw } 'A_READBACK_DUPLICATE'
}
foreach ($field in @('format', 'plan')) {
    Test-Case "Wrong fixed $field refuses" {
        $f = Fixture; $f[$field] = 'other'
        Expect-Refusal { Get-ExperimentAReleaseStringFields (Json-Bytes $f) } 'A_READBACK_FORMAT'
    }
}
foreach ($raw in @((Bytes '[]'), (Bytes 'null'), (Bytes '"text"'), (Bytes '1'))) {
    Test-Case 'Non-object root refuses' {
        Expect-Refusal { Get-ExperimentAReleaseStringFields $raw } 'A_READBACK_OBJECT'
    }
}
foreach ($text in @('{', '{/*comment*/}', '{"plan":"x",}', '{"n":NaN}', '{}{}')) {
    Test-Case 'Malformed or non-standard JSON refuses' {
        Expect-Refusal { Get-ExperimentAReleaseStringFields (Bytes $text) } 'A_READBACK_JSON'
    }
}
Test-Case 'Invalid UTF-8 refuses' {
    Expect-Refusal { Get-ExperimentAReleaseStringFields ([byte[]]@(0xC3, 0x28)) } 'A_READBACK_JSON'
}
Test-Case 'Excessive JSON nesting refuses' {
    Expect-Refusal { Get-ExperimentAReleaseStringFields (Bytes (('[' * 10) + (']' * 10))) } 'A_READBACK_JSON'
}
foreach ($raw in @($null, [byte[]]@(), [byte[]]::new(32769))) {
    Test-Case 'Null empty or oversized bytes refuse' {
        Expect-Refusal { Get-ExperimentAReleaseStringFields $raw } 'A_READBACK_SIZE'
    }
}
Test-Case 'Trailing whitespace cannot hide byte mismatch' {
    Expect-Refusal { Assert-ExperimentAReleaseReadback $valid (Bytes (([Text.Encoding]::UTF8.GetString($valid)) + ' ')) } 'A_READBACK_BYTES'
}
Test-Case 'Same schema but changed value refuses' {
    $f = Fixture; $f.owner_run_comment = '8888888888'
    Expect-Refusal { Assert-ExperimentAReleaseReadback $valid (Json-Bytes $f) } 'A_READBACK_BYTES'
}
Test-Case 'Changed UTC timestamp refuses' {
    $f = Fixture; $f.not_before = '2030-01-02T03:04:06Z'
    Expect-Refusal { Assert-ExperimentAReleaseReadback $valid (Json-Bytes $f) } 'A_READBACK_BYTES'
}
Test-Case 'Reordered fields cannot substitute semantic equality' {
    $f = Fixture
    $reverse = [ordered]@{}
    foreach ($key in @('expires_at', 'not_before', 'freeze_sha256', 'owner_run_comment', 'plan', 'format')) {
        $reverse[$key] = $f[$key]
    }
    Expect-Refusal { Assert-ExperimentAReleaseReadback $valid (Json-Bytes $reverse) } 'A_READBACK_BYTES'
}
Test-Case 'Exact maximum size remains bounded and verifies' {
    $padded = Bytes (([Text.Encoding]::UTF8.GetString($valid)) + (' ' * (32768 - $valid.Length)))
    Require ((Assert-ExperimentAReleaseReadback $padded $padded).ReadbackVerified)
}
Test-Case 'Equivalent escaped JSON still differs in bytes' {
    $raw = Bytes (([Text.Encoding]::UTF8.GetString($valid)).Replace('2030', '\u0032030'))
    Expect-Refusal { Assert-ExperimentAReleaseReadback $valid $raw } 'A_READBACK_BYTES'
}
Test-Case 'Malformed expected bytes cannot bless readback' {
    Expect-Refusal { Assert-ExperimentAReleaseReadback (Bytes '{}') $valid } 'A_READBACK_FIELDS'
}
Test-Case 'Malformed readback cannot be accepted' {
    Expect-Refusal { Assert-ExperimentAReleaseReadback $valid (Bytes '{}') } 'A_READBACK_FIELDS'
}
Test-Case 'Parser disposal does not invalidate copied strings' {
    $fields = Get-ExperimentAReleaseStringFields $valid
    Require ($fields.Count -eq 6 -and $fields['plan'] -ceq 'A-FULLPIPE-ONCE-31e6d76-v1')
}
Test-Case 'Expired-looking fixture is only a readback observation' {
    $f = Fixture; $f.not_before = '2000-01-01T00:00:00Z'; $f.expires_at = '2000-01-01T00:01:00Z'
    $raw = Json-Bytes $f
    Require (-not (Assert-ExperimentAReleaseReadback $raw $raw).NativeRunAuthorized)
}
Write-Output "PASS: $script:caseCount pure in-memory cases; no native experiment or record disposition."
