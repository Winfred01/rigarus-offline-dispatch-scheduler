param(
    [Parameter(Mandatory = $true)][string]$Executable,
    [switch]$PreserveSyntheticProfile,
    [string]$DiagnosticLog,
    [string]$UiaDiagnosticLog,
    [switch]$ReopenBeforeClear,
    [switch]$SeededSetup,
    [switch]$UnobservedChoice,
    [switch]$ObserveEvents
)
$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'
$tokens = $null; $parseErrors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile($source, [ref]$tokens, [ref]$parseErrors)
if ($parseErrors.Count) { throw 'Official verifier parse failed.' }
# Import functions only, never execute its main or alter its assertions.
foreach ($node in $ast.FindAll({ param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] }, $false)) {
    . ([scriptblock]::Create($node.Extent.Text))
}
. (Join-Path $PSScriptRoot 'TauriAcceptanceSupport.ps1')
. (Join-Path $PSScriptRoot 'TauriUiaDiagnostics.ps1')
. (Join-Path $PSScriptRoot 'TauriSqliteSnapshot.ps1')
. (Join-Path $PSScriptRoot 'TauriGuidedTour.ps1')
. (Join-Path $PSScriptRoot 'TauriForemanChoice.ps1')
$waits = Get-AcceptanceWaits 'Default' @{}
$acceptanceLog = Get-AcceptanceLogPath $DiagnosticLog
$uiaDiagnosticLog = Get-AcceptanceLogPath $UiaDiagnosticLog
$script:uiaLastOperation = 'foreman:launch'; $script:uiaLastControl = $null; $script:uiaLastOption = $null
$originalIndex = ${function:Select-FieldIndex}
$originalButton = ${function:Invoke-Button}
$originalForemen = ${function:Test-Foremen}
function Write-ForemanBoundary($Window, [string]$Stage) {
    $script:uiaLastOperation = 'foreman:' + $Stage
    $control = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.PropertyCondition]::new($automationId, 'foreman-employee'))
    $current = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.PropertyCondition]::new($automationId, 'foreman-current'))
    $button = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.AndCondition]::new(
            [Windows.Automation.PropertyCondition]::new($name, 'Save Foreman'),
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Button)))
    $script:uiaLastControl = $control
    $foreground = [RigarusForemanWindow]::GetForegroundWindow()
    [uint32]$foregroundPid = 0
    [RigarusForemanWindow]::GetWindowThreadProcessId($foreground, [ref]$foregroundPid) | Out-Null
    $states = @($Window.FindAll([Windows.Automation.TreeScope]::Descendants, [Windows.Automation.Condition]::TrueCondition) |
        Where-Object { $_.Current.Name -match '^(Loading Foreman|Saving Foreman|Foreman saved\.|Current Foreman:)' } |
        Select-Object -First 6 | ForEach-Object { Protect-UiaDiagnosticText $_.Current.Name })
    Write-UiaDiagnostic 'foreman-boundary' ([ordered]@{
        owner = 'foreman'; stage = $Stage; pid = $process.Id; hwnd = $process.MainWindowHandle.ToInt64()
        foregroundHwnd = $foreground.ToInt64(); foregroundPid = $foregroundPid
        current = Get-UiaElementSnapshot $current; choice = Get-UiaElementSnapshot $control
        controlType = $(if ($control) { $control.Current.ControlType.ProgrammaticName } else { $null })
        save = Get-UiaElementSnapshot $button; status = $states; dirtyState = 'Not exposed by UIA'
    })
    if ($control) { Write-UiaChoiceState $Stage $Window $control 'foreman-employee' $timer }
}
function Invoke-Button($Window, [string]$Label) {
    # Current operation owns its own failure, never an earlier Tour Skip.
    $script:uiaLastOperation = 'button:' + $Label
    $script:uiaLastControl = $null; $script:uiaLastOption = $null
    if ($Label -eq 'Save Foreman') { Write-ForemanBoundary $Window 'before-save' }
    & $originalButton $Window $Label
    if ($Label -eq 'Save Foreman') { Write-ForemanBoundary $Window 'after-save-invoke' }
}
function Select-FieldIndex($Window, [string]$Id, [int]$Index) {
    if ($Id -ne 'foreman-employee') { & $originalIndex $Window $Id $Index; return }
    if ($Index -eq 0 -and $ReopenBeforeClear) {
        Write-ForemanBoundary $Window 'before-reopen'
        $beforeReopen = Get-SyntheticAssignmentDigest
        Close-Dashboard $process
        $process.Dispose(); $sidecar.Dispose()
        $script:process = Start-Dashboard
        $Window = Get-DashboardWindow $process
        $script:window = $Window
        $script:sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
        Invoke-AcceptanceTour -Mode Regression -Retained -TimeoutSeconds $waits.GuiTimeoutSeconds -Observe {
            Get-AcceptanceTourObservation $Window $process
        } -Activate { throw 'Retained tour must not activate a preference.' }
        Open-SyntheticForeman $Window
        Assert-TableColumn $Window 'Foreman change records' 2 @('Synthetic Foreman B (#2)', 'Synthetic Foreman A (#1)')
        if ((Get-SyntheticAssignmentDigest) -cne $beforeReopen) { throw 'Foreman reopen changed SQLite.' }
        Write-ForemanBoundary $Window 'after-reopen'
        # Test-Foremen's caller continues with the newly owned window.
        Set-Variable -Name Window -Value $Window -Scope 1
    }
    if ($UnobservedChoice) {
        # Same original input sequence and timing, no inter-key observations.
        $observer = $null
        if ($ObserveEvents) { $observer = Start-ForemanEvents $Window }
        try { & $originalIndex $Window $Id $Index }
        finally { if ($observer) { Stop-ForemanEvents $observer } }
        return
    }
    Write-ForemanBoundary $Window ('index-' + $Index + '-before-focus')
    $control = Find-Control $Window $automationId $Id
    $control.SetFocus()
    Start-Sleep -Milliseconds 100
    Write-ForemanBoundary $Window ('index-' + $Index + '-before-home')
    [Windows.Forms.SendKeys]::SendWait('{HOME}')
    Start-Sleep -Milliseconds 100
    Write-ForemanBoundary $Window ('index-' + $Index + '-after-home')
    for ($i = 0; $i -lt $Index; $i++) {
        [Windows.Forms.SendKeys]::SendWait('{DOWN}')
        Start-Sleep -Milliseconds 100
    }
    Write-ForemanBoundary $Window ('index-' + $Index + '-before-enter')
    [Windows.Forms.SendKeys]::SendWait('{ENTER}')
    Start-Sleep -Milliseconds 100
    Write-ForemanBoundary $Window ('index-' + $Index + '-after-enter')
}
$timer = [Diagnostics.Stopwatch]::StartNew(); $process = $null; $sidecar = $null; $window = $null
$phase = 'foreman-probe'; $exitCode = 0; $runRoot = $null
try {
    Add-Type -AssemblyName System.Windows.Forms, UIAutomationClient, UIAutomationTypes
    if ($ObserveEvents) { . (Join-Path $PSScriptRoot 'TauriForemanEvents.ps1') }
    Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class RigarusForemanWindow {
 [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hwnd,out uint pid);
}
'@
    $Executable = (Resolve-Path -LiteralPath $Executable).Path
    $runRoot = Join-Path ([IO.Path]::GetTempPath()) ('rigarus-tauri-smoke-' + [Guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $runRoot | Out-Null
    $root = $runRoot
    if ($SeededSetup) {
        $backend = Join-Path $PSScriptRoot '../src/Rigarus.Backend'
        & (Join-Path $backend '.venv/Scripts/python.exe') (Join-Path $backend 'tests/foreman_clear_fixture.py') $root
        if ($LASTEXITCODE) { throw 'New synthetic fixture setup failed.' }
    }
    $name = [Windows.Automation.AutomationElement]::NameProperty
    $automationId = [Windows.Automation.AutomationElement]::AutomationIdProperty
    $valuePattern = [Windows.Automation.ValuePattern]::Pattern
    $process = Start-Dashboard
    $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    Invoke-AcceptanceTour -Mode Regression -TimeoutSeconds $waits.GuiTimeoutSeconds -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { param($label) Invoke-AcceptanceTourButton $window $process $label }
    if ($SeededSetup) {
        Open-SyntheticForeman $window
        $retained = Find-Control $window $automationId 'foreman-current'
        if ($retained.Current.Name -notmatch 'Synthetic Foreman B renamed.*Inactive.*No longer marked Foreman eligible') {
            throw 'Seeded invalid B warning missing.'
        }
        Select-FieldIndex $window 'foreman-employee' 0
        $window = $script:window
        Invoke-Button $window 'Save Foreman'
        Find-Control $window $name 'Foreman saved.' | Out-Null
        Assert-TableColumn $window 'Foreman change records' 2 @('Unassigned', 'Synthetic Foreman B (#2)', 'Synthetic Foreman A (#1)')
        Select-FieldIndex $window 'foreman-employee' 1
        Invoke-Button $window 'Save Foreman'
        Find-Control $window $name 'Foreman saved.' | Out-Null
        Assert-TableColumn $window 'Foreman change records' 2 @('Synthetic Foreman A (#1)', 'Unassigned', 'Synthetic Foreman B (#2)', 'Synthetic Foreman A (#1)')
    }
    else {
        Test-Crews $window
        & $originalForemen $window
    }
    $before = Get-SyntheticAssignmentDigest
    [IO.File]::WriteAllText((Join-Path $root 'probe-before-final-reopen.txt'), $before)
    Close-Dashboard $process
    $process.Dispose(); $sidecar.Dispose()
    $process = Start-Dashboard; $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    Invoke-AcceptanceTour -Mode Regression -Retained -TimeoutSeconds $waits.GuiTimeoutSeconds -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { throw 'Retained tour must not activate a preference.' }
    Open-SyntheticForeman $window
    Assert-TableColumn $window 'Foreman change records' 2 @('Synthetic Foreman A (#1)', 'Unassigned', 'Synthetic Foreman B (#2)', 'Synthetic Foreman A (#1)')
    if ((Get-SyntheticAssignmentDigest) -cne $before) { throw 'Final reopen changed SQLite.' }
    [IO.File]::WriteAllText((Join-Path $root 'probe-after-final-reopen.txt'), (Get-SyntheticAssignmentDigest))
    Close-Dashboard $process
    Write-AcceptanceEvent 'PASS' 'foreman-probe' $timer 0 'fourRows=reopened noReadWrites=true clearOnce=true'
} catch {
    $originalFailure = $_
    $failedOperation = $uiaLastOperation
    try { if ($window) { Write-ForemanBoundary $window 'failure' } }
    catch { Write-UiaDiagnostic 'foreman-boundary-error' @{ owner = $failedOperation; chain = @(Get-UiaExceptionChain $_.Exception) } }
    Write-UiaFailure $originalFailure $failedOperation $window $uiaLastControl $uiaLastOption
    $exitCode = Get-AcceptanceExitCode $originalFailure $phase $timer
} finally {
    Stop-AcceptanceProcess $process 'desktop-cleanup' $waits.ExitTimeoutSeconds
    Stop-AcceptanceProcess $sidecar 'sidecar-cleanup' $waits.ExitTimeoutSeconds
    if ($runRoot) { Write-Host ('Synthetic profile retained: ' + $runRoot) }
}
exit $exitCode
