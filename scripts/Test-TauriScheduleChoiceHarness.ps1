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
