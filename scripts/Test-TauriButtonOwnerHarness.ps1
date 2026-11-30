$ErrorActionPreference = 'Stop'
$tokens = $null; $errors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Verifier parse failed.' }
$node = $ast.FindAll({ param($n)
    $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Invoke-Button'
}, $false) | Select-Object -First 1
. ([scriptblock]::Create($node.Extent.Text))
function Find-Control { param($Window, $Property, $Value, [switch]$Button)
    if ($script:missing) { throw 'synthetic-missing-button' }
    $script:target
}
function Wait-For { param($Description, $Probe)
    if (& $Probe) { throw 'Synthetic disabled fixture became enabled.' }
    throw 'synthetic-disabled-button'
}
foreach ($case in @('missing', 'disabled')) {
    $script:uiaLastOperation = 'tour:Skip Tour'
    $script:uiaLastControl = 'stale-tour'; $script:uiaLastOption = 'stale-option'
    $script:missing = $case -eq 'missing'
    $script:target = [pscustomobject]@{ Current = @{ IsEnabled = $false } }
    $failure = $null
    try { Invoke-Button 'owned-synthetic-window' 'Save Foreman' }
    catch { $failure = $_ }
    if (-not $failure -or $failure.Exception.Message -cne ('synthetic-' + $case + '-button')) {
        throw 'Original locate/disabled failure was swallowed or changed.'
    }
    if ($script:uiaLastOperation -cne ('button:Save Foreman:' + $(if ($missing) { 'locate' } else { 'enabled' }))) {
        throw 'Foreman failure incorrectly retained earlier tour owner.'
    }
    if ($null -ne $script:uiaLastOption) { throw 'Earlier option leaked into button operation.' }
    if ($missing -and $null -ne $script:uiaLastControl) { throw 'Missing button retained stale control.' }
    if (-not $missing -and -not [object]::ReferenceEquals($script:uiaLastControl, $target)) {
        throw 'Disabled-button failure did not retain actual target.'
    }
    Write-Host ('PASS: current button owner ' + $case)
}
