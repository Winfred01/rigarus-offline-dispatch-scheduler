# Shared bounded controller; callbacks separate synthetic tool contracts from native UIA.
function Invoke-AcceptanceTour {
    param(
        [ValidateSet('FirstRun', 'Regression')][string]$Mode,
        [scriptblock]$Observe,
        [scriptblock]$Activate,
        [scriptblock]$OnWelcome = {},
        [ValidateRange(1, 300)][int]$TimeoutSeconds,
        [switch]$Retained
    )
    $clock = [Diagnostics.Stopwatch]::StartNew()
    $state = @{ Last = $null; Stable = -1L }
    function Read-Tour {
        $next = & $Observe
        if ($null -eq $next -or $next.WelcomeCount -gt 1 -or $next.ModalCount -gt 1) {
            throw 'Tour observation is missing or contains multiple modals.'
        }
        if ($next.WelcomeCount -eq 1 -and ($next.Step -lt 1 -or $next.Step -gt 9)) {
            throw 'Tour step does not match the nine-step contract.'
        }
        $state.Last = $next
        $next
    }
    function Wait-Tour([string]$Stage, [scriptblock]$TourPredicate) {
        Write-AcceptanceEvent 'START' 'guided-tour' $clock $TimeoutSeconds "mode=$Mode stage=$Stage retained=$Retained"
        Wait-AcceptanceProbe 'guided-tour' $TimeoutSeconds {
            $next = Read-Tour
            & $TourPredicate $next
        } {
            "mode=$Mode stage=$Stage welcome=$($state.Last.WelcomeCount) step=$($state.Last.Step) modal=$($state.Last.ModalCount)"
        } $clock | Out-Null
    }
    if ($Retained) {
        Wait-Tour 'retained-dismissal' {
            param($next)
            if ($next.WelcomeCount) { throw 'Unexpected tour after retained dismissal; do not silently Skip.' }
            if (-not $next.Ready -or $next.ModalCount) { $state.Stable = -1L; return $false }
            if ($state.Stable -lt 0) { $state.Stable = $clock.ElapsedMilliseconds }
            ($clock.ElapsedMilliseconds - $state.Stable) -ge 400
        }
        return
    }
    Wait-Tour 'welcome' {
        param($next)
        if ($next.WelcomeCount -eq 1 -and $next.Step -ne 1) { throw 'Fresh first-run tour must start at step one.' }
        $next.WelcomeCount -eq 1 -and $next.Step -eq 1
    }
    & $OnWelcome
    if ($Mode -eq 'FirstRun') {
        foreach ($expected in 1..9) {
            if ($state.Last.Step -ne $expected) { throw 'Tour skipped or repeated a step.' }
            & $Activate $(if ($expected -eq 9) { 'Finish Tour' } else { 'Next' })
            if ($expected -lt 9) {
                $following = $expected + 1
                Wait-Tour "step-$following" {
                    param($next)
                    if ($next.WelcomeCount -eq 1 -and $next.Step -gt $following) { throw 'Tour advanced more than once.' }
                    $next.WelcomeCount -eq 1 -and $next.Step -eq $following
                }
                # Respect the actual UI's 350ms rapid-click guard; part of the shared deadline.
                Start-Sleep -Milliseconds 380
            }
        }
    }
    else { & $Activate 'Skip Tour' }
    Wait-Tour 'workbench' { param($next) -not $next.WelcomeCount -and -not $next.ModalCount -and $next.Ready }
}

function Get-AcceptanceTourObservation($Window, $Process) {
    Restore-AcceptanceWindow $Process
    if ($Window.Current.NativeWindowHandle -ne $script:uiaOwnedHandle.ToInt32()) { throw 'Tour window handle changed.' }
    $dialogs = @($Window.FindAll([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.PropertyCondition]::new(
            [Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Window)))
    $welcome = @($dialogs | Where-Object { $_.Current.Name -ceq 'Welcome to Rigarus Dispatch' })
    $step = 0
    if ($welcome.Count -eq 1) {
        $heading = $welcome[0].FindFirst([Windows.Automation.TreeScope]::Descendants,
            [Windows.Automation.PropertyCondition]::new(
                [Windows.Automation.AutomationElement]::AutomationIdProperty, 'tour-step-heading'))
        if ($heading -and $heading.Current.Name -match '^Step ([1-9]) of 9(?:\s|$)') { $step = [int]$Matches[1] }
    }
    $readyButton = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.AndCondition]::new(
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::NameProperty, 'Job Schedule'),
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Button)))
    [pscustomobject]@{ WelcomeCount = $welcome.Count; ModalCount = $dialogs.Count; Step = $step;
        Ready = [bool]($readyButton -and $readyButton.Current.IsEnabled) }
}

function Invoke-AcceptanceTourButton($Window, $Process, [string]$Label) {
    $observed = Get-AcceptanceTourObservation $Window $Process
    if ($observed.WelcomeCount -ne 1 -or $observed.ModalCount -ne 1) { throw 'Tour action requires exactly one owned Welcome.' }
    $dialog = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.AndCondition]::new(
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::NameProperty, 'Welcome to Rigarus Dispatch'),
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Window)))
    $buttons = @($dialog.FindAll([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.AndCondition]::new(
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::NameProperty, $Label),
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Button))))
    if ($buttons.Count -ne 1 -or -not $buttons[0].Current.IsEnabled) { throw 'Expected exactly one enabled owned tour action.' }
    Write-UiaOperation ('tour:' + $Label) 'before' $Window $buttons[0]
    $buttons[0].SetFocus()
    $buttons[0].GetCurrentPattern([Windows.Automation.InvokePattern]::Pattern).Invoke()
    Write-UiaOperation ('tour:' + $Label) 'after' $Window $null
}
