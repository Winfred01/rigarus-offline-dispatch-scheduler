#requires -Version 7.0
# Test-only, function-only replacement for the failed OUTER readback block.
# No file/path/clock input, record writing, launcher or native authorization.

function Get-ExperimentAReleaseStringFields {
    param([AllowNull()][AllowEmptyCollection()][byte[]]$Raw)

    if ($null -eq $Raw -or $Raw.Length -eq 0 -or $Raw.Length -gt 32768) {
        throw 'A_READBACK_SIZE'
    }
    try {
        $text = [Text.UTF8Encoding]::new($false, $true).GetString($Raw)
        $options = [Text.Json.JsonDocumentOptions]::new()
        $options.MaxDepth = 8
        $document = [Text.Json.JsonDocument]::Parse($text, $options)
    }
    catch {
        throw 'A_READBACK_JSON'
    }
    try {
        if ($document.RootElement.ValueKind -ne [Text.Json.JsonValueKind]::Object) {
            throw 'A_READBACK_OBJECT'
        }
        $required = @('format', 'plan', 'owner_run_comment', 'freeze_sha256', 'not_before', 'expires_at')
        $fields = [Collections.Generic.Dictionary[string, string]]::new([StringComparer]::Ordinal)
        foreach ($property in $document.RootElement.EnumerateObject()) {
            if ($fields.ContainsKey($property.Name)) { throw 'A_READBACK_DUPLICATE' }
            if ($property.Name -cnotin $required) { throw 'A_READBACK_FIELDS' }
            if ($property.Value.ValueKind -ne [Text.Json.JsonValueKind]::String) {
                throw 'A_READBACK_STRING'
            }
            $fields.Add($property.Name, $property.Value.GetString())
        }
        if ($fields.Count -ne $required.Count) { throw 'A_READBACK_FIELDS' }
        if ($fields['format'] -cne 'rigarus-a-run-release-v1' -or
            $fields['plan'] -cne 'A-FULLPIPE-ONCE-31e6d76-v1') {
            throw 'A_READBACK_FORMAT'
        }
        return ,$fields
    }
    finally {
        $document.Dispose()
    }
}

function Assert-ExperimentAReleaseReadback {
    param(
        [AllowNull()][AllowEmptyCollection()][byte[]]$WrittenBytes,
        [AllowNull()][AllowEmptyCollection()][byte[]]$ReadbackBytes
    )

    $written = Get-ExperimentAReleaseStringFields $WrittenBytes
    $readback = Get-ExperimentAReleaseStringFields $ReadbackBytes
    # Compare the complete serialized bytes. Semantic JSON equality is weaker.
    if ([Convert]::ToBase64String($WrittenBytes) -cne [Convert]::ToBase64String($ReadbackBytes)) {
        throw 'A_READBACK_BYTES'
    }
    foreach ($key in $written.Keys) {
        if ($readback[$key] -isnot [string] -or $readback[$key] -cne $written[$key]) {
            throw 'A_READBACK_VALUE'
        }
    }
    # This is a static readback observation, NEVER a permission or live lease.
    # Frozen validation of owner consent, IDs/hashes, UTC syntax/freshness,
    # identities and the remaining supervision budget is still mandatory.
    return [pscustomobject]@{
        ReadbackVerified = $true
        NativeRunAuthorized = $false
        FieldCount = $readback.Count
    }
}
