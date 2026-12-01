$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'TauriOfflineEnvironment.ps1')
$now = [datetime]::SpecifyKind([datetime]'2026-12-01T12:00:00', [DateTimeKind]::Utc)
$script:checks = 0
function Assert-License($Records, [bool]$Ready, [string]$Reason) {
    $result = Get-OfflineWindowsLicenseDecision $Records $now
    if ($result.Ready -ne $Ready -or $result.Reason -cne $Reason) { throw "License decision mismatch: $Reason" }
    $script:checks++
}
function New-SyntheticLicense {
    return @{
        ApplicationID = '55c92734-d682-4d71-983e-d6ec3f16059f'
        LicenseIsAddon = $false; LicenseStatus = 1
        Name = 'Windows Synthetic'; Description = 'Windows Operating System, RETAIL channel'
        EvaluationEndDate = [datetime]'1601-01-01'; GracePeriodRemaining = 0
    }
}

Assert-License @() $false 'missing-or-ambiguous-windows-license'
Assert-License $null $false 'missing-or-ambiguous-windows-license'
Assert-License @((New-SyntheticLicense), (New-SyntheticLicense)) $false 'missing-or-ambiguous-windows-license'
Assert-License @((New-SyntheticLicense)) $true 'technical-license-ready-entitlement-separate'
$utcEmpty = [datetime]::SpecifyKind([datetime]'1601-01-01', [DateTimeKind]::Utc)
foreach ($empty in @($utcEmpty, $utcEmpty.ToLocalTime(), [datetime]::MinValue)) {
    $record = New-SyntheticLicense; $record.EvaluationEndDate = $empty
    Assert-License @($record) $true 'technical-license-ready-entitlement-separate'
}
$record = New-SyntheticLicense; $record.EvaluationEndDate = $now.AddDays(-1).ToLocalTime()
Assert-License @($record) $false 'evaluation-expired'
foreach ($status in @(0, 2, 3, 4, 5, 6)) {
    $record = New-SyntheticLicense; $record.LicenseStatus = $status
    Assert-License @($record) $false 'windows-not-currently-licensed'
}
foreach ($change in @(@{ ApplicationID = 'synthetic-wrong-product' }, @{ LicenseIsAddon = $true }, @{ LicenseIsAddon = $null })) {
    $record = New-SyntheticLicense
    foreach ($key in $change.Keys) { $record[$key] = $change[$key] }
    Assert-License @($record) $false 'windows-not-currently-licensed'
}
$record = New-SyntheticLicense; $record.Description = ''
Assert-License @($record) $false 'license-edition-unverified'
$record = New-SyntheticLicense; $record.EvaluationEndDate = 'unreadable'
Assert-License @($record) $false 'evaluation-expiry-unreadable'
$record = New-SyntheticLicense; $record.EvaluationEndDate = [datetime]'1999-01-01'
Assert-License @($record) $false 'evaluation-expired'
$record = New-SyntheticLicense; $record.Name = 'Windows Synthetic Evaluation'
Assert-License @($record) $false 'evaluation-validity-unverified'
$record.EvaluationEndDate = $now.AddDays(10); $record.GracePeriodRemaining = 10
Assert-License @($record) $true 'technical-license-ready-entitlement-separate'
$record.EvaluationEndDate = $now
Assert-License @($record) $false 'evaluation-expired'
$record.EvaluationEndDate = $now.AddTicks(-1)
Assert-License @($record) $false 'evaluation-expired'
$record.EvaluationEndDate = $now.AddDays(10); $record.GracePeriodRemaining = 0
Assert-License @($record) $false 'evaluation-validity-unverified'
$record = New-SyntheticLicense
$invalidTime = [datetime]::SpecifyKind($now, [DateTimeKind]::Unspecified)
if ((Get-OfflineWindowsLicenseDecision @($record) $invalidTime).Reason -cne 'observation-time-unverified') { throw 'Unverified clock accepted.' }
$script:checks++

$testRoot = Join-Path ([IO.Path]::GetTempPath()) ('rigarus-offline-environment-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $testRoot | Out-Null
try {
    foreach ($name in @('TauriOfflineEnvironment.ps1', 'Test-TauriOfflineEnvironmentHarness.ps1', 'Test-TauriOfflineInstall.ps1', 'New-TauriAcceptanceKit.ps1')) {
        $tokens = $null; $errors = $null
        [void][Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot $name), [ref]$tokens, [ref]$errors)
        if ($errors.Count) { throw "PowerShell parse failed: $name" }
        $script:checks++
    }
    # Real entry-point dispatch, synthetic CIM evidence, no installer or GUI starts.
    $installer = Join-Path $testRoot 'Rigarus-Dispatch-x64-setup.exe'
    Set-Content -LiteralPath $installer -Value 'Synthetic inert installer - must never execute'
    New-Item -ItemType File -Path (Join-Path $testRoot 'Test-TauriDesktop.ps1') | Out-Null
    @{ commit = ('a' * 40); installerSha256 = (Get-FileHash $installer -Algorithm SHA256).Hash } |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $testRoot 'build.json')
    $entry = Join-Path $PSScriptRoot 'Test-TauriOfflineInstall.ps1'
    foreach ($scenario in @('expired', 'unlicensed', 'unavailable', 'ambiguous')) {
        $log = Join-Path $testRoot ($scenario + '.log')
        $wrapper = Join-Path $testRoot ($scenario + '.ps1')
        $body = @'
param($Entry, $Kit, $Log)
function Get-CimInstance {
    param($ClassName, $OperationTimeoutSec, $Filter, $Property, $ErrorAction)
    if ($ClassName -eq 'Win32_OperatingSystem') { return [pscustomobject]@{ BuildNumber = 26100; ProductType = 1 } }
    if ($ClassName -ne 'SoftwareLicensingProduct') { throw 'Unexpected CIM class.' }
    if ('SCENARIO' -eq 'unavailable') { throw 'Synthetic read denied; no real license probe.' }
    $record = [pscustomobject]@{
        ApplicationID = '55c92734-d682-4d71-983e-d6ec3f16059f'; LicenseIsAddon = $false
        LicenseStatus = $(if ('SCENARIO' -eq 'unlicensed') { 0 } else { 1 })
        Name = 'Windows Synthetic Evaluation'; Description = 'Windows Operating System, TIMEBASED_EVAL channel'
        EvaluationEndDate = [datetime]::UtcNow.AddDays(-1); GracePeriodRemaining = 0
    }
    if ('SCENARIO' -eq 'ambiguous') { return @($record, $record) }
    return $record
}
function Start-Process { throw 'Installer must not start for an unqualified environment.' }
& $Entry -KitDirectory $Kit -DiagnosticLog $Log
exit $LASTEXITCODE
'@
        $body.Replace('SCENARIO', $scenario) | Set-Content -LiteralPath $wrapper -Encoding UTF8
        $process = Start-Process -FilePath (Join-Path $PSHOME 'powershell.exe') -ArgumentList @(
            '-NoProfile', '-File', ('"{0}"' -f $wrapper), '-Entry', ('"{0}"' -f $entry),
            '-Kit', ('"{0}"' -f $testRoot), '-Log', ('"{0}"' -f $log)) -WindowStyle Hidden -PassThru
        try {
            if (-not $process.WaitForExit(15000) -or $process.ExitCode -ne 3 -or
                (Get-Content $log -Tail 1) -notmatch '^status=BLOCKED phase=environment .*license=') {
                throw "Pre-install gate failed: $scenario exit=$($process.ExitCode) event=$((Get-Content $log -Tail 1))"
            }
        }
        finally { $process.Dispose() }
        $script:checks++
    }
    $kit = Join-Path $testRoot 'kit'
    & (Join-Path $PSScriptRoot 'New-TauriAcceptanceKit.ps1') -Installer $installer -Commit ('a' * 40) -OutputDirectory $kit
    if ((Get-FileHash (Join-Path $kit 'TauriOfflineEnvironment.ps1')).Hash -cne
        (Get-FileHash (Join-Path $PSScriptRoot 'TauriOfflineEnvironment.ps1')).Hash) { throw 'Kit omitted/mutated preflight helper.' }
    $script:checks++
    if ((Get-Content $entry -Raw) -match 'ExecutionPolicy\s+Bypass') { throw 'Installer worker bypasses execution policy.' }
    $script:checks++
    Write-Host "Offline environment harness: $script:checks checks PASS (synthetic contract/entry-point tests; not VM licensing or installation qualification)."
}
finally {
    $resolved = [IO.Path]::GetFullPath($testRoot)
    $prefix = [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\') + '\rigarus-offline-environment-'
    if (-not $resolved.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) { throw 'Refuse unsafe fixture cleanup.' }
    Remove-Item -LiteralPath $resolved -Recurse -Force
}
