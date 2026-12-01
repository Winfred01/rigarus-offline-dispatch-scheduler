# Technical licensing readiness only; not proof of legal entitlement.
# Never activate, rearm, install a key, change the clock, or change system policy.
function Get-OfflineWindowsLicenseDecision {
    param([AllowNull()][object[]]$Records, [Parameter(Mandatory = $true)][datetime]$ObservedUtc)

    $blocked = { param($Reason) [pscustomobject]@{ Ready = $false; Reason = $Reason } }
    if ($null -eq $Records -or $Records.Count -ne 1) {
        return (& $blocked 'missing-or-ambiguous-windows-license')
    }
    $record = $Records[0]
    if ($null -eq $record -or
        $record.ApplicationID -ne '55c92734-d682-4d71-983e-d6ec3f16059f' -or
        $record.LicenseIsAddon -isnot [bool] -or $record.LicenseIsAddon -or
        $record.LicenseStatus -ne 1) {
        return (& $blocked 'windows-not-currently-licensed')
    }
    if ($ObservedUtc.Kind -ne [DateTimeKind]::Utc -or $ObservedUtc.Year -lt 2026) {
        return (& $blocked 'observation-time-unverified')
    }
    if ([string]::IsNullOrWhiteSpace($record.Name) -or
        [string]::IsNullOrWhiteSpace($record.Description)) {
        return (& $blocked 'license-edition-unverified')
    }
    $evaluation = ($record.Name + ' ' + $record.Description) -match '(?i)eval|time.?based'
    $expiry = $record.EvaluationEndDate
    if ($null -ne $expiry -and $expiry -isnot [datetime]) {
        return (& $blocked 'evaluation-expiry-unreadable')
    }
    # CIM localizes its UTC empty-date sentinel; compare the represented instant.
    $emptyTicks = ([datetime]'1601-01-01').Ticks
    $hasExpiry = $null -ne $expiry -and $expiry.Ticks -ne 0 -and
        -not ($expiry.Kind -eq [DateTimeKind]::Unspecified -and $expiry.Ticks -eq $emptyTicks) -and
        $expiry.ToUniversalTime().Ticks -ne $emptyTicks
    if ($hasExpiry -and $expiry.ToUniversalTime() -le $ObservedUtc) {
        return (& $blocked 'evaluation-expired')
    }
    if ($evaluation -and (-not $hasExpiry -or $record.GracePeriodRemaining -le 0)) {
        return (& $blocked 'evaluation-validity-unverified')
    }
    return [pscustomobject]@{ Ready = $true; Reason = 'technical-license-ready-entitlement-separate' }
}

function Get-OfflineWindowsLicenseReadiness {
    try {
        # Base Windows products with an installed key; no key values are returned/logged.
        $records = @(Get-CimInstance -ClassName SoftwareLicensingProduct -OperationTimeoutSec 15 `
            -Filter "ApplicationID='55c92734-d682-4d71-983e-d6ec3f16059f' AND LicenseIsAddon=FALSE AND PartialProductKey IS NOT NULL" `
            -Property ApplicationID, LicenseIsAddon, LicenseStatus, Name, Description, EvaluationEndDate, GracePeriodRemaining `
            -ErrorAction Stop)
        return Get-OfflineWindowsLicenseDecision $records ([datetime]::UtcNow)
    }
    catch {
        # Do not leak raw CIM exceptions, product keys, computer names or paths.
        return [pscustomobject]@{ Ready = $false; Reason = 'licensing-probe-unavailable' }
    }
}
