param(
    [Parameter(Mandatory = $true)][string]$Executable,
    [switch]$PreserveSyntheticProfile,
    [string]$DiagnosticLog,
    [string]$UiaDiagnosticLog,
    [switch]$ObserveFields,
    [switch]$FullForemen
)
$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'
$tokens = $null; $errors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile($source, [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Official verifier parse failed.' }
foreach ($f in $ast.EndBlock.Statements | Where-Object { $_ -is [Management.Automation.Language.FunctionDefinitionAst] }) {
    . ([scriptblock]::Create($f.Extent.Text))
}
foreach ($file in @('TauriAcceptanceSupport.ps1', 'TauriUiaDiagnostics.ps1', 'TauriSqliteSnapshot.ps1', 'TauriGuidedTour.ps1', 'TauriForemanChoice.ps1', 'TauriFixtureKeys.ps1')) {
    . (Join-Path $PSScriptRoot $file)
}
$waits = Get-AcceptanceWaits 'Default' @{}
$acceptanceLog = Get-AcceptanceLogPath $DiagnosticLog
$uiaDiagnosticLog = Get-AcceptanceLogPath $UiaDiagnosticLog
$originalButton = ${function:Invoke-Button}
$originalIndex = ${function:Select-FieldIndex}
$script:employeeSaveCalls = 0
function Write-EmployeeBoundary($Window, [string]$Stage) {
    if (-not $script:uiaOwnedHandle -or $Window.Current.NativeWindowHandle -ne $script:uiaOwnedHandle.ToInt64() -or $Window.Current.ProcessId -ne $process.Id) { throw 'Employee probe lost exact HWND/PID.' }
    $data = [ordered]@{ owner = 'employee-save'; stage = $Stage; dirty = 'Not exposed'; busy = 'Not inferred'
        window = Get-UiaElementSnapshot $Window; fields = @(); saveCalls = $script:employeeSaveCalls }
    foreach ($id in @('employee-name', 'employee-home-crew', 'employee-skill', 'employee-foreman-eligible', 'employee-active')) {
        $field = $Window.FindFirst([Windows.Automation.TreeScope]::Descendants,
            [Windows.Automation.PropertyCondition]::new($automationId, $id))
        $item = @{ id = $id; state = Get-UiaElementSnapshot $field }
        if ($field) { $item.required = [string]$field.GetCurrentPropertyValue([Windows.Automation.AutomationElement]::IsRequiredForFormProperty, $true) }
        $data.fields += $item
    }
    $buttons = @($Window.FindAll([Windows.Automation.TreeScope]::Descendants,
        [Windows.Automation.AndCondition]::new(
            [Windows.Automation.PropertyCondition]::new($name, 'Save employee'),
            [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty,[Windows.Automation.ControlType]::Button))))
    $data.save = $(if ($buttons.Count -eq 1) { Get-UiaElementSnapshot $buttons[0] } else { @{ count = $buttons.Count } })
    $focused = Get-UiaFocusedElement
    if ($focused -and $focused.Current.AutomationId -like 'employee-*') { $data.focus = Get-UiaElementSnapshot $focused }
    $data.messages = @($Window.FindAll([Windows.Automation.TreeScope]::Descendants,[Windows.Automation.Condition]::TrueCondition) |
        Where-Object { $_.Current.Name -match 'Employee saved|is required|Select a level|Select a crew|must|Unable|Saving' } |
        Select-Object -First 12 | ForEach-Object { Protect-UiaDiagnosticText $_.Current.Name })
    Write-UiaDiagnostic 'employee-boundary' $data
}
function Invoke-Button($Window, [string]$Label) {
    if ($Label -eq 'Save employee') {
        $script:employeeSaveCalls++
        if ($ObserveFields) { Write-EmployeeBoundary $Window 'before-single-save' }
    }
    & $originalButton $Window $Label
    if ($Label -eq 'Save employee' -and $ObserveFields) { Write-EmployeeBoundary $Window 'after-single-save' }
}
function Select-FieldIndex($Window, [string]$Id, [int]$Index) {
    if ($ObserveFields -and $Id -like 'employee-*') { Write-EmployeeBoundary $Window ('before-' + $Id) }
    & $originalIndex $Window $Id $Index
    if ($ObserveFields -and $Id -like 'employee-*') { Write-EmployeeBoundary $Window ('after-' + $Id) }
}
$timer = [Diagnostics.Stopwatch]::StartNew(); $process = $null; $sidecar = $null; $window = $null
$phase = 'employee-save-probe'; $exitCode = 0
$runRoot = Join-Path ([IO.Path]::GetTempPath()) ('rigarus-tauri-smoke-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
$root = $runRoot
try {
    Add-Type -AssemblyName System.Windows.Forms, UIAutomationClient, UIAutomationTypes
    $Executable = (Resolve-Path -LiteralPath $Executable).Path
    $name = [Windows.Automation.AutomationElement]::NameProperty
    $automationId = [Windows.Automation.AutomationElement]::AutomationIdProperty
    $valuePattern = [Windows.Automation.ValuePattern]::Pattern
    Initialize-FixtureKeys
    $process = Start-Dashboard; $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    Invoke-AcceptanceTour -Mode Regression -TimeoutSeconds 30 -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { param($label) Invoke-AcceptanceTourButton $window $process $label }
    Test-Crews $window
    if ($FullForemen) { Test-Foremen $window }
    else {
        Invoke-Button $window 'Crews'; Invoke-Button $window 'New crew'
        Set-Field $window 'crew-name' 'Synthetic Tower Home'
        Select-FieldIndex $window 'crew-type' 1
        Invoke-Button $window 'Save crew'; Find-Control $window $name 'Crew saved.' | Out-Null
        foreach ($person in @('Synthetic Foreman A', 'Synthetic Foreman B')) {
            Invoke-Button $window 'Employees'; Invoke-Button $window 'New employee'
            Set-Field $window 'employee-name' $person
            Select-FieldIndex $window 'employee-home-crew' 2
            Select-FieldIndex $window 'employee-skill' 1
            Select-FieldIndex $window 'employee-foreman-eligible' 1
            Invoke-Button $window 'Save employee'
            Find-Control $window $name 'Employee saved.' | Out-Null
            Find-Control $window $name ('Edit ' + $person) | Out-Null
        }
        Assert-TableColumn $window 'Employee records' 1 @('Synthetic Tower Home (Tower #2)', 'Synthetic Tower Home (Tower #2)')
        Assert-TableColumn $window 'Employee records' 4 @('Unverified', 'Unverified')
    }
    $before = Get-SyntheticAssignmentDigest
    [IO.File]::WriteAllText((Join-Path $root 'employee-before-reopen.txt'), $before)
    Close-Dashboard $process; $process.Dispose(); $sidecar.Dispose()
    Initialize-FixtureKeys
    $process = Start-Dashboard; $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    Invoke-AcceptanceTour -Mode Regression -Retained -TimeoutSeconds 30 -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { throw 'Retained tour must not activate.' }
    Invoke-Button $window 'Employees'
    Find-Control $window $name 'Edit Synthetic Foreman A' | Out-Null
    Find-Control $window $name $(if ($FullForemen) { 'Edit Synthetic Foreman B renamed' } else { 'Edit Synthetic Foreman B' }) | Out-Null
    Assert-TableColumn $window 'Employee records' 1 @('Synthetic Tower Home (Tower #2)', 'Synthetic Tower Home (Tower #2)')
    if ($FullForemen) {
        Open-SyntheticForeman $window
        Assert-TableColumn $window 'Foreman change records' 2 @('Synthetic Foreman A (#1)', 'Unassigned', 'Synthetic Foreman B (#2)', 'Synthetic Foreman A (#1)')
    }
    $after = Get-SyntheticAssignmentDigest
    if ($before -cne $after) { throw 'Employee reopen changed complete logical data.' }
    [IO.File]::WriteAllText((Join-Path $root 'employee-after-reopen.txt'), $after)
    Close-Dashboard $process
    Write-AcceptanceEvent 'PASS' 'employee-save-probe' $timer 0 ('reopened=true saveCalls=' + $script:employeeSaveCalls)
} catch {
    $failure = $_; $operation = $uiaLastOperation
    try { if ($window) { Write-EmployeeBoundary $window 'failure' } } catch { Write-UiaDiagnostic 'employee-boundary-error' @{ chain = @(Get-UiaExceptionChain $_.Exception) } }
    Write-UiaFailure $failure $operation $window $uiaLastControl $uiaLastOption
    $exitCode = Get-AcceptanceExitCode $failure $phase $timer
} finally {
    Stop-AcceptanceProcess $process 'desktop-cleanup' 12
    Stop-AcceptanceProcess $sidecar 'sidecar-cleanup' 12
    Write-Host ('Synthetic profile retained: ' + $root)
    Write-AcceptanceEvent 'INFO' 'synthetic-profile-retained' $timer 0 ('profile=' + (Split-Path -Leaf $root))
}
exit $exitCode
