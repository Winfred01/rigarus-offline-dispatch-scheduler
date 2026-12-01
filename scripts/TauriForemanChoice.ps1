# Acceptance-only exact choices. No Save, Store, HTTP or product state mutation.
function Send-ForemanChoiceKeys([string]$Keys) {
    Send-FixtureNavigation $Keys
}

function Select-ForemanField($Window, [string]$Id, [int]$Index) {
    $labels = switch ($Id) {
        'foreman-employee' { @('Unassigned (clear appointment)',
                ('Synthetic Foreman A (#1) ' + [char]0x2014 + ' Home: Synthetic Tower Home'),
                ('Synthetic Foreman B (#2) ' + [char]0x2014 + ' Home: Synthetic Tower Home')) }
        'crew-type' { @('Civil', 'Tower') }
        'employee-home-crew' { @('Select a crew', 'Synthetic Civil 02 (Civil #1)', 'Synthetic Tower Home (Tower #2)') }
        'employee-skill' { @('Select a level', '1', '2', '3') }
        'employee-active' { @('Active', 'Inactive') }
        'employee-foreman-eligible' { @('Not eligible', 'Eligible') }
        default { throw 'Unsupported synthetic Foreman field.' }
    }
    if ($Index -lt 0 -or $Index -ge $labels.Count) { throw 'Invalid synthetic Foreman choice index.' }
    if ($Id -in @('employee-home-crew', 'employee-skill') -and $Index -eq 0) {
        throw 'Required synthetic Employee field cannot select its placeholder.'
    }
    $expected = $labels[$Index]
    $context = @{ control = $null; focusSent = $false; expandAttempts = 0; lastExpandMs = -1000 }
    $choiceTimer = [Diagnostics.Stopwatch]::StartNew()
    $condition = [Windows.Automation.PropertyCondition]::new($automationId, $Id)
    function Read-ForemanChoice {
        $controls = @($Window.FindAll([Windows.Automation.TreeScope]::Descendants, $condition))
        if ($controls.Count -gt 1) { throw 'Synthetic Foreman choice is ambiguous.' }
        if (-not $controls.Count) { return $null }
        $control = $controls[0]; $context.control = $control
        if (-not $control.Current.IsEnabled -or $control.Current.IsOffscreen) { return $null }
        $value = $null; $expand = $null
        if (-not $control.TryGetCurrentPattern($valuePattern, [ref]$value) -or
            -not $control.TryGetCurrentPattern([Windows.Automation.ExpandCollapsePattern]::Pattern, [ref]$expand)) {
            throw [NotSupportedException]::new('Synthetic Foreman choice needs Value and ExpandCollapse.')
        }
        @{ control = $control; value = [string]$value.Current.Value; expand = $expand
            expanded = $expand.Current.ExpandCollapseState -eq [Windows.Automation.ExpandCollapseState]::Expanded
            collapsed = $expand.Current.ExpandCollapseState -eq [Windows.Automation.ExpandCollapseState]::Collapsed }
    }
    function Wait-ForemanChoice([string]$Stage, [scriptblock]$ChoiceStateProbe) {
        $script:uiaLastOperation = "choice:${Id}:$Stage"
        Wait-For "foreman-$Stage" {
            $state = Read-ForemanChoice
            if ($state) {
                $script:uiaLastControl = $state.control; $script:uiaLastOption = $null
                & $ChoiceStateProbe $state
            }
        } $choiceTimer | Out-Null
    }
    try {
        Write-UiaOperation "choice:${Id}:read" 'before' $Window $null
        Wait-ForemanChoice 'focus' { param($state)
            if ($state.control.Current.HasKeyboardFocus -and (Test-UiaOwnedForeground)) { return $true }
            if (-not $context.focusSent) {
                $context.focusSent = $true
                Write-UiaOperation "choice:${Id}:focus" 'before' $Window $state.control
                $state.control.SetFocus()
            }
            $false
        }
        $state = Read-ForemanChoice
        if ($Id -eq 'foreman-employee') {
            # A stationary pointer over the native popup can suppress Home.
            # Park without clicking; the worker restores it after app cleanup.
            Park-FixturePointer
            $state = Read-ForemanChoice
            if (-not $state -or -not $state.control.Current.HasKeyboardFocus -or -not (Test-UiaOwnedForeground)) {
                throw 'Foreman pointer guard lost owned focus.'
            }
        }
        if ($state.value -cne $expected) {
            Wait-ForemanChoice 'expanded' { param($state)
                if (-not (Test-UiaOwnedForeground)) { return $false }
                if ($state.expanded) { return $true }
                # Known UIA Expand can return without opening. Re-read first;
                # retry only still-Collapsed setup, at most3 times within the
                # same deadline, spaced250ms. Never retry selection or Save.
                if ($state.collapsed -and $context.expandAttempts -lt 3 -and
                    $choiceTimer.ElapsedMilliseconds - $context.lastExpandMs -ge 250) {
                    $context.expandAttempts++
                    $context.lastExpandMs = $choiceTimer.ElapsedMilliseconds
                    Write-UiaOperation "choice:${Id}:expand" 'before' $Window $state.control
                    $state.expand.Expand()
                }
                $false
            }
            # Never resend after uncertain input. A wrong label must time out,
            # not continue to Save, and all waits share the original deadline.
            $script:uiaLastOperation = "choice:${Id}:keys"
            if (-not (Test-UiaOwnedForeground)) { throw 'Foreman choice lost owned foreground before input.' }
            Send-ForemanChoiceKeys '{HOME}'
            Wait-ForemanChoice 'home-acknowledged' { param($state) $state.value -ceq $labels[0] }
            for ($choiceIndex = 1; $choiceIndex -le $Index; $choiceIndex++) {
                $state = Read-ForemanChoice
                if (-not $state.expanded -or -not (Test-UiaOwnedForeground)) {
                    throw 'Synthetic choice lost expansion/foreground before one-time Down.'
                }
                $script:uiaLastOperation = "choice:${Id}:down-$choiceIndex"
                Send-ForemanChoiceKeys '{DOWN}'
                Wait-ForemanChoice "down-$choiceIndex-acknowledged" { param($state) $state.value -ceq $labels[$choiceIndex] }
            }
            Wait-ForemanChoice 'value-acknowledged' { param($state) $state.value -ceq $expected }
        }
        $state = Read-ForemanChoice
        if ($state.expanded) {
            if (-not (Test-UiaOwnedForeground)) { throw 'Foreman choice lost owned foreground before Enter.' }
            $script:uiaLastOperation = "choice:${Id}:enter"
            Send-ForemanChoiceKeys '{ENTER}'
        }
        Wait-ForemanChoice 'committed' { param($state) $state.value -ceq $expected -and $state.collapsed }
        Write-UiaOperation "choice:${Id}:verified" 'after' $Window $context.control
    }
    catch {
        Write-UiaFailure $_ $uiaLastOperation $Window $context.control $null
        throw
    }
}
