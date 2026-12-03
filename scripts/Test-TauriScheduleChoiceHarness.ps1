$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'TauriUiaDiagnostics.ps1')
$separator = ' ' + [char]0x00B7 + ' '
foreach ($kind in @('Small', 'Civil', 'Tower', 'Other')) {
    foreach ($id in @(1, 10, 101)) {
        $legacy = $kind + $separator + "Work Item #$id" + $separator + '2 Crew(s), 10 half-day(s)'
        $day = 'SYN-14-UI' + $separator + $kind + $separator + "WorkItem #$id"
        foreach ($target in @(1, 10, 101)) {
            $expected = $target -eq $id
            if ((Test-UiaAssignmentChoiceLabel 'assignment-work-item' $legacy "Work Item #$target") -ne $expected -or
                (Test-UiaAssignmentChoiceLabel 'day-editor-work' $day "WorkItem #$target") -ne $expected) {
                throw 'Assignment identity confused a numeric prefix or work type.'
            }
        }
    }
}
foreach ($bad in @(
    'Civil Work Item #1 2 Crew(s), 10 half-day(s)',
    ('Civil' + $separator + 'Work Item #01' + $separator + '2 Crew(s), 10 half-day(s)'),
    ('Civil' + $separator + 'Work Item #1 extra' + $separator + '2 Crew(s), 10 half-day(s)'),
    ('Civil' + $separator + 'Work Item #1' + $separator + '0 Crew(s), 10 half-day(s)'))) {
    if (Test-UiaAssignmentChoiceLabel 'assignment-work-item' $bad 'Work Item #1') { throw 'Malformed identity accepted.' }
}
if ((Test-UiaAssignmentChoiceLabel 'day-editor-work' ('OTHER-JOB' + $separator + 'Civil' + $separator + 'WorkItem #1') 'WorkItem #1') -or
    (Test-UiaAssignmentChoiceLabel 'assignment-crew' ('Civil' + $separator + 'Work Item #1' + $separator + '2 Crew(s), 10 half-day(s)') 'Work Item #1') -or
    (Test-UiaAssignmentChoiceLabel 'assignment-project' ('SYN-14-UI-extra' + $separator + 'Site (#1)') 'SYN-14-UI') -or
    -not (Test-UiaAssignmentChoiceLabel 'assignment-project' ('SYN-14-UI' + $separator + 'Site (#1)') 'SYN-14-UI')) {
    throw 'Assignment matching escaped its control/project scope.'
}
foreach ($slot in @('AM', 'PM')) {
    if ((ConvertTo-UiaLegacyCardLabel "Draft 10, SYN-14-UI, 2026-12-31 $slot, Assignment Test Crew") -cne
        "LegacyHalfDay 10 SYN-14-UI 2026-12-31 $slot") { throw 'Legacy projection lost identity or slot.' }
}
foreach ($bad in @('Draft 0, SYN-14-UI, 2026-12-31 AM, Assignment Test Crew',
    'Draft 1, CUSTOMER, 2026-12-31 AM, Assignment Test Crew',
    'Draft 1, SYN-14-UI, 2026-12-31 Full Day, Assignment Test Crew')) {
    $rejected = $false
    try { ConvertTo-UiaLegacyCardLabel $bad | Out-Null } catch { $rejected = $true }
    if (-not $rejected) { throw 'Non-synthetic/malformed legacy projection accepted.' }
}
Write-Host 'PASS: Exact assignment IDs across all work types, numeric-prefix rejection, scoped project/control matching and AM/PM source projection.'

# Exercise the real assignment-entry function with synthetic providers only.
# A wrong seed, an opened writer gate, or a mutating close must stop before the
# legacy editor is reached. No OS input, EXE or SQLite access occurs here.
$tokens = $null; $errors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile(
    (Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Desktop verifier parse failed.' }
$entry = @($ast.EndBlock.Statements | Where-Object {
    $_ -is [Management.Automation.Language.FunctionDefinitionAst] -and $_.Name -ceq 'Open-SyntheticAssignment'
})
if ($entry.Count -ne 1) { throw 'Missing/ambiguous assignment entry function.' }
& {
    . ([scriptblock]::Create($entry[0].Extent.Text))
    function Invoke-Button($Window, $Label) { $script:actions.Add($Label) }
    function Set-Field { }
    function Get-SyntheticAssignmentDigest {
        $script:reads++
        if ($script:case -ceq 'mutating-close' -and $script:reads -gt 1) { 'changed' } else { 'unchanged' }
    }
    function Find-Control($Window, $Property, $Value, [switch]$Button) {
        if ($Value -ceq 'day-editor-work') {
            $choice = [pscustomobject]@{ Current = @{ Value = ('SYN-14-UI' + $separator + 'Tower' + $separator + 'WorkItem #' + $(if ($script:case -ceq 'wrong-seed') { 101 } else { 10 })) } }
            $control = [pscustomobject]@{ Pattern = $choice }
            $control | Add-Member ScriptMethod GetCurrentPattern { param($pattern) $this.Pattern }
            return $control
        }
        [pscustomobject]@{ Current = @{ IsEnabled = $script:case -ceq 'writer-open' } }
    }
    function Wait-For($Description, $Probe) { if (-not (& $Probe)) { throw 'Synthetic seed was rejected.' } }
    function Open-LegacySchedule { $script:actions.Add('explicit-legacy') }
    function Select-AssignmentChoice($Window, $Id, $Keys, $ExpectedChoice) { $script:actions.Add("$Id=$ExpectedChoice") }
    function Write-AcceptanceEvent { }
    foreach ($script:case in @('valid', 'wrong-seed', 'writer-open', 'mutating-close')) {
        $script:actions = [Collections.Generic.List[string]]::new(); $script:reads = 0
        $failure = $null
        try { Open-SyntheticAssignment $null 10 } catch { $failure = $_ }
        if (@($script:actions | Where-Object { $_ -like 'Save*' }).Count) { throw 'Entry regression attempted a save.' }
        if ($script:case -ceq 'valid') {
            if ($failure -or ($script:actions -join '|') -cne 'Projects|Search|SYN-14-UI|Assign Work Item 10|Close without saving|explicit-legacy|Assign Work Item|assignment-project=SYN-14-UI|assignment-work-item=Work Item #10') {
                throw 'Valid entry did not verify and close Full Day before explicit legacy selection.'
            }
        }
        elseif (-not $failure -or $script:actions.Contains('explicit-legacy')) {
            throw 'Unsafe or incorrect Full Day entry reached legacy editing.'
        }
    }
}
Write-Host 'PASS: Actual entry function preserves Full Day default and stops wrong seed, open writer gate or mutating close before legacy editing.'
