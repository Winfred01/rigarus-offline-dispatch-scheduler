$ErrorActionPreference = 'Stop'
$errors = $null; $tokens = $null
$path = Join-Path $PSScriptRoot 'Test-TauriForemanHome.ps1'
$ast = [Management.Automation.Language.Parser]::ParseFile($path, [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Foreman Home verifier must parse in PowerShell5.1.' }
$source = $ast.Extent.Text
foreach ($helper in @('TauriFixtureKeys.ps1', 'TauriForemanChoice.ps1', 'TauriProjectUnicode.ps1')) {
    if ($source -notmatch [regex]::Escape($helper)) { throw 'Minimal verifier lost an existing protocol.' }
}
if ($source.IndexOf('Initialize-FixtureKeys') -gt $source.IndexOf('$process = Start-Dashboard') -or
    $source.IndexOf('Initialize-ProjectUnicodeInput') -gt $source.IndexOf('$process = Start-Dashboard')) {
    throw 'Native inputs must initialize before the timed desktop sequence.'
}
Write-Host 'PASS: Foreman Home probe reuses and prepares both existing protocols'
if ($source -notmatch "Get-AcceptanceWaits 'Default' @\{\}" -or $source -match 'Start-Sleep|SendWait|::Send\(|\.Save\(') {
    throw 'Probe changed budgets, added direct transport or a fixed delay.'
}
if ($source -notmatch 'Test-Foremen \$window' -or $source -notmatch 'Test-Crews \$window' -or
    $source -notmatch 'Final Foreman reopen changed SQLite' -or
    $source -notmatch "@\('Synthetic Foreman A \(#1\)', 'Unassigned', 'Synthetic Foreman B \(#2\)', 'Synthetic Foreman A \(#1\)'\)") {
    throw 'Probe lost real setup, exact four history rows or reopen digest.'
}
Write-Host 'PASS: Foreman Home probe preserves official lifecycle and reopen assertions'
if ($source -notmatch 'if \(\$ObserveChoice\)' -or $source -notmatch 'if \(-not \$script:homeTrace\)' -or
    $source -notmatch 'owner = ''foreman-employee''' -or $source -match 'owner = ''working-owner''') {
    throw 'Opt-in observer lost exact current Foreman ownership/default passthrough.'
}
if ($source -notmatch 'Get-UiaExceptionChain' -or $source -notmatch '\$script:uiaLastOperation = \$savedOperation') {
    throw 'Observer can misattribute or replace the actual failed operation.'
}
Write-Host 'PASS: bounded observers are opt-in and preserve Foreman exception ownership'
if ($source -notmatch 'if \(-not \$ObserveChoice -or \$RendererTracePort -lt 1024\)' -or
    $source -notmatch 'remote-debugging-address=127.0.0.1' -or
    $source -notmatch "'rigarus-tauri-smoke-' \+ \[guid\]::NewGuid\(\)" -or
    $source -match 'RIGARUS_DRAFT_RESTORE_TEST|RIGARUS_DAILY|Remove-Item|Stop-Process') {
    throw 'Probe lost new synthetic profile/loopback scope or gained a forbidden gate/cleanup.'
}
Write-Host 'PASS: Foreman diagnostic listener is explicit and isolated; no gate or destructive cleanup'
