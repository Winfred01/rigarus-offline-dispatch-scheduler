$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
. (Join-Path $PSScriptRoot 'TauriForemanChoice.ps1')
$automationId = [Windows.Automation.AutomationElement]::AutomationIdProperty
$valuePattern = [Windows.Automation.ValuePattern]::Pattern
function Test-UiaOwnedForeground { $model.foreground }
function Park-FixturePointer {
    $model.parkCalls++
    if ($model.badPark) { throw 'Synthetic pointer guard failure.' }
    $model.pointerOverPopup = $false
}
function Write-UiaOperation { param($Operation, $Stage, $Window, $Control)
    $script:uiaLastOperation = $Operation; $script:uiaLastControl = $Control
}
function Write-UiaFailure { param($ErrorRecord, $Operation, $Window, $Control, $Option) }
function Wait-For { param($Description, $Probe, $Timer)
    $model.timers.Add($Timer)
    do {
        if (& $Probe) { return }
        Start-Sleep -Milliseconds 5
    } while ($Timer.ElapsedMilliseconds -lt 800)
    throw ('Synthetic timeout: ' + $Description)
}
function Send-ForemanChoiceKeys([string]$Keys) {
    $model.keys.Add($Keys)
    if ($Keys -eq '{ENTER}') {
        if (-not $model.ignoreEnter) { $model.expand.Current.ExpandCollapseState = [Windows.Automation.ExpandCollapseState]::Collapsed }
        if ($model.wrongCommit) { $model.value.Current.Value = 'Wrong employee' }
    }
    elseif ($Keys -eq '{HOME}') {
        if (-not $model.ignoreKeys -and -not $model.pointerOverPopup) { $model.index = 0; $model.value.Current.Value = $model.labels[0] }
        if ($model.keysClose) { $model.expand.Current.ExpandCollapseState = [Windows.Automation.ExpandCollapseState]::Collapsed }
    }
    elseif ($Keys -eq '{DOWN}') {
        $model.downCalls++
        if ($model.downCalls -ne $model.dropDown) {
            $model.index++; $model.value.Current.Value = $model.labels[$model.index]
        }
    }
    else { throw 'Unexpected or repeated synthetic key sequence.' }
}
function New-ForemanChoiceModel {
    $m = [pscustomobject]@{
        index = 0; downCalls = 0; dropDown = -1; parkCalls = 0; badPark = $false; pointerOverPopup = $false; labels = @('Unassigned (clear appointment)')
        foreground = $true; ignoreFocus = $false; ignoreExpand = $false; ignoreKeys = $false
        ignoreEnter = $false; wrongCommit = $false; keysClose = $false; ambiguous = $false
        unsupported = $false; keys = [Collections.Generic.List[string]]::new()
        timers = [Collections.Generic.List[object]]::new(); focusCalls = 0; expandCalls = 0; silentExpands = 0
        value = [pscustomobject]@{ Current = [pscustomobject]@{ Value = 'Retained invalid B' } }
        expand = [pscustomobject]@{ Current = [pscustomobject]@{ ExpandCollapseState = [Windows.Automation.ExpandCollapseState]::Collapsed } }
        control = [pscustomobject]@{ Current = [pscustomobject]@{ IsEnabled = $true; IsOffscreen = $false; HasKeyboardFocus = $false } }
        window = [pscustomobject]@{}
    }
    foreach ($item in @($m.expand, $m.control, $m.window)) { $item | Add-Member NoteProperty model $m }
    $m.expand | Add-Member ScriptMethod Expand {
        $this.model.expandCalls++
        if (-not $this.model.ignoreExpand -and $this.model.expandCalls -gt $this.model.silentExpands) {
            $this.Current.ExpandCollapseState = [Windows.Automation.ExpandCollapseState]::Expanded
        }
    }
    $m.control | Add-Member ScriptMethod SetFocus {
        $this.model.focusCalls++
        if (-not $this.model.ignoreFocus) { $this.Current.HasKeyboardFocus = $true }
    }
    $m.control | Add-Member ScriptMethod TryGetCurrentPattern {
        param($id, [ref]$result)
        if ($this.model.unsupported) { return $false }
        $result.Value = if ($id -eq $valuePattern) { $this.model.value } else { $this.model.expand }
        $true
    }
    $m.window | Add-Member ScriptMethod FindAll {
        param($scope, $condition)
        if ($this.model.ambiguous) { @($this.model.control, $this.model.control) }
        else { @($this.model.control) }
    }
    $m
}
foreach ($case in @('normal', 'keys-close', 'already-selected', 'silent-expand-once', 'missing-focus', 'missing-expand',
        'dropped-keys', 'missing-enter', 'wrong-commit', 'ambiguous', 'unsupported', 'foreground-lost', 'pointer-guard-failure')) {
    $script:model = New-ForemanChoiceModel
    switch ($case) {
        'keys-close' { $model.keysClose = $true }
        'already-selected' { $model.value.Current.Value = 'Unassigned (clear appointment)' }
        'silent-expand-once' { $model.silentExpands = 1 }
        'missing-focus' { $model.ignoreFocus = $true }
        'missing-expand' { $model.ignoreExpand = $true }
        'dropped-keys' { $model.ignoreKeys = $true }
        'missing-enter' { $model.ignoreEnter = $true }
        'wrong-commit' { $model.wrongCommit = $true }
        'ambiguous' { $model.ambiguous = $true }
        'unsupported' { $model.unsupported = $true }
        'foreground-lost' { $model.foreground = $false }
        'pointer-guard-failure' { $model.badPark = $true }
    }
    $failure = $null
    try { Select-ForemanField $model.window 'foreman-employee' 0 }
    catch { $failure = $_ }
    $expectedSuccess = $case -in @('normal', 'keys-close', 'already-selected', 'silent-expand-once')
    if ($expectedSuccess -eq [bool]$failure) { throw "Wrong Foreman protocol result: $case / $failure" }
    if (@($model.keys | Where-Object { $_ -eq '{HOME}' }).Count -gt 1 -or
        @($model.keys | Where-Object { $_ -eq '{ENTER}' }).Count -gt 1) { throw 'Uncertain keys were resent.' }
    if ($model.focusCalls -gt 1 -or $model.expandCalls -gt 3) { throw 'Focus/expand action exceeded fixed bound.' }
    if ($model.parkCalls -gt 1 -or ($model.badPark -and $model.keys.Count)) { throw 'Pointer guard retried or unguarded input escaped.' }
    if ($case -in @('keys-close', 'already-selected', 'dropped-keys', 'missing-focus', 'missing-expand', 'foreground-lost') -and
        $model.keys.Contains('{ENTER}')) { throw 'Unacknowledged/closed choice received blind Enter.' }
    if ($model.timers.Count) {
        foreach ($clock in $model.timers) {
            if (-not [object]::ReferenceEquals($clock, $model.timers[0])) { throw 'Waits replaced the total deadline.' }
        }
    }
    Write-Host ('PASS: Foreman protocol ' + $case)
}
foreach ($bad in @(@{ Id = 'working-owner'; Index = 0 }, @{ Id = 'foreman-employee'; Index = -1 },
        @{ Id = 'employee-active'; Index = 2 })) {
    $rejected = $false
    try { Select-ForemanField $model.window $bad.Id $bad.Index } catch { $rejected = $true }
    if (-not $rejected) { throw 'Unsupported choice accepted.' }
    Write-Host 'PASS: Foreman protocol invalid-contract'
}

$script:model = New-ForemanChoiceModel
$model.labels = @('Unassigned (clear appointment)',
    ('Synthetic Foreman A (#1) ' + [char]0x2014 + ' Home: Synthetic Tower Home'),
    ('Synthetic Foreman B (#2) ' + [char]0x2014 + ' Home: Synthetic Tower Home'))
$model.index = 1; $model.value.Current.Value = $model.labels[1]; $model.pointerOverPopup = $true
Select-ForemanField $model.window 'foreman-employee' 2
if ($model.parkCalls -ne 1 -or ($model.keys -join ',') -cne '{HOME},{DOWN},{DOWN},{ENTER}' -or
    $model.value.Current.Value -cne $model.labels[2] -or
    $model.expand.Current.ExpandCollapseState -ne [Windows.Automation.ExpandCollapseState]::Collapsed) {
    throw 'Pointer overlap regression lost one-time safe navigation or exact commit.'
}
Write-Host 'PASS: pointer overlap guarded before unchanged Home/Down/Down/Enter and precise Collapsed commit'

foreach ($case in @('home-crew', 'skill', 'crew-type', 'dropped-first-down', 'dropped-second-down', 'required-wrong-commit', 'required-no-commit')) {
    $script:model = New-ForemanChoiceModel
    $model.labels = @('Select a crew', 'Synthetic Civil 02 (Civil #1)', 'Synthetic Tower Home (Tower #2)')
    $id = 'employee-home-crew'; $index = 2
    if ($case -eq 'skill') { $id = 'employee-skill'; $index = 1; $model.labels = @('Select a level', '1', '2', '3') }
    if ($case -eq 'crew-type') { $id = 'crew-type'; $index = 1; $model.labels = @('Civil', 'Tower') }
    if ($case -eq 'required-no-commit') { $model.ignoreEnter = $true }
    if ($case -eq 'dropped-first-down') { $model.dropDown = 1 }
    if ($case -eq 'dropped-second-down') { $model.dropDown = 2 }
    if ($case -eq 'required-wrong-commit') { $model.wrongCommit = $true }
    $failure = $null
    try { Select-ForemanField $model.window $id $index } catch { $failure = $_ }
    if (($case -in @('home-crew', 'skill', 'crew-type')) -eq [bool]$failure) { throw "Wrong required Employee result: $case / $failure" }
    if ($model.downCalls -gt $index -or @($model.keys | Where-Object { $_ -eq '{HOME}' }).Count -ne 1) { throw 'Required choice retried navigation.' }
    if ($model.parkCalls -ne 0) { throw 'Foreman-only pointer guard changed Employee/Crew navigation.' }
    if ($case -like 'dropped-*' -and $model.keys.Contains('{ENTER}')) { throw 'Unconfirmed required choice reached Enter.' }
    foreach ($clock in $model.timers) { if (-not [object]::ReferenceEquals($clock, $model.timers[0])) { throw 'Required choice reset deadline.' } }
    Write-Host ('PASS: required Employee protocol ' + $case)
}
foreach ($id in @('employee-home-crew', 'employee-skill')) {
    $rejected = $false
    try { Select-ForemanField $model.window $id 0 } catch { $rejected = $true }
    if (-not $rejected) { throw 'Required placeholder accepted.' }
    Write-Host ('PASS: required placeholder rejected ' + $id)
}
