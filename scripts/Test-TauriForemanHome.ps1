param(
    [Parameter(Mandatory = $true)][string]$Executable,
    [Parameter(Mandatory = $true)][string]$DiagnosticLog,
    [Parameter(Mandatory = $true)][string]$UiaDiagnosticLog,
    [switch]$PreserveSyntheticProfile,
    [switch]$ObserveChoice,
    [ValidateRange(0, 65535)][int]$RendererTracePort = 0
)
$ErrorActionPreference = 'Stop'
$errors = $null; $tokens = $null
$ast = [Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Official verifier parse failed.' }
foreach ($node in $ast.EndBlock.Statements | Where-Object { $_ -is [Management.Automation.Language.FunctionDefinitionAst] }) {
    . ([scriptblock]::Create($node.Extent.Text))
}
foreach ($file in @('TauriAcceptanceSupport.ps1', 'TauriUiaDiagnostics.ps1', 'TauriSqliteSnapshot.ps1',
        'TauriGuidedTour.ps1', 'TauriForemanChoice.ps1', 'TauriFixtureKeys.ps1', 'TauriProjectUnicode.ps1')) {
    . (Join-Path $PSScriptRoot $file)
}
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Initialize-FixtureKeys
Initialize-ProjectUnicodeInput
$Executable = (Resolve-Path -LiteralPath $Executable).Path
$waits = Get-AcceptanceWaits 'Default' @{}
$acceptanceLog = Get-AcceptanceLogPath $DiagnosticLog
$uiaDiagnosticLog = Get-AcceptanceLogPath $UiaDiagnosticLog
$name = [Windows.Automation.AutomationElement]::NameProperty
$automationId = [Windows.Automation.AutomationElement]::AutomationIdProperty
$valuePattern = [Windows.Automation.ValuePattern]::Pattern
$IncludeAssignments = $true; $IncludeForemen = $true
$runRoot = Join-Path ([IO.Path]::GetTempPath()) ('rigarus-tauri-smoke-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
$root = $runRoot; $process = $null; $sidecar = $null; $window = $null; $exitCode = 0
$timer = [Diagnostics.Stopwatch]::StartNew(); $phase = 'foreman-home'
$uiaLastOperation = 'foreman-home:launch'; $uiaLastControl = $null; $uiaLastOption = $null
if ($RendererTracePort) {
    if (-not $ObserveChoice -or $RendererTracePort -lt 1024) { throw 'Renderer observation requires the explicit bounded observer mode.' }
    $body = ${function:Start-Dashboard}.ToString()
    $original = "'--force-renderer-accessibility'"
    if (-not $body.Contains($original)) { throw 'Diagnostic launch contract changed.' }
    $replacement = "('--force-renderer-accessibility --remote-debugging-address=127.0.0.1 --remote-debugging-port={0}' -f `$RendererTracePort)"
    ${function:Start-Dashboard} = [scriptblock]::Create($body.Replace($original, $replacement))
}
$originalButton = ${function:Invoke-Button}
function Invoke-Button($Window, [string]$Label) {
    $script:uiaLastOperation = 'button:' + $Label
    $script:uiaLastControl = $null; $script:uiaLastOption = $null
    & $originalButton $Window $Label
}
if ($ObserveChoice) {
    . (Join-Path $PSScriptRoot 'TauriUiaChoiceTrace.ps1')
    . (Join-Path $PSScriptRoot 'TauriOwnedInputTrace.ps1')
    Initialize-UiaChoiceTrace
    Initialize-OwnedInputTrace
    Add-Type -TypeDefinition @'
using System; using System.Runtime.InteropServices;
public static class RigarusForemanPopup {
 [StructLayout(LayoutKind.Sequential)] public struct GUI {public int size;public uint flags;public IntPtr active,focus,capture,menu,move,caret;public int left,top,right,bottom;}
 [DllImport("user32.dll")] public static extern bool GetGUIThreadInfo(uint thread,ref GUI info);
 [DllImport("user32.dll")] public static extern IntPtr GetWindow(IntPtr window,uint relation);
 [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr window,out uint pid);
}
'@
    $originalSelect = ${function:Select-ForemanField}
    $originalKeys = ${function:Send-ForemanChoiceKeys}
    function Write-ForemanHomeBoundary([string]$Stage) {
        $savedOperation = $script:uiaLastOperation
        $control = $script:homeWindow.FindFirst([Windows.Automation.TreeScope]::Descendants,
            [Windows.Automation.PropertyCondition]::new($automationId, 'foreman-employee'))
        Write-UiaChoiceState $Stage $script:homeWindow $control 'foreman-employee' $script:homeTimer
        $gui = [RigarusForemanPopup+GUI]::new()
        $gui.size = [Runtime.InteropServices.Marshal]::SizeOf($gui)
        $available = [RigarusForemanPopup]::GetGUIThreadInfo(0, [ref]$gui)
        [uint32]$focusPid = 0
        [RigarusForemanPopup]::GetWindowThreadProcessId($gui.focus, [ref]$focusPid) | Out-Null
        $save = $script:homeWindow.FindFirst([Windows.Automation.TreeScope]::Descendants,
            [Windows.Automation.AndCondition]::new(
                [Windows.Automation.PropertyCondition]::new($name, 'Save Foreman'),
                [Windows.Automation.PropertyCondition]::new([Windows.Automation.AutomationElement]::ControlTypeProperty, [Windows.Automation.ControlType]::Button)))
        Write-UiaDiagnostic 'foreman-popup' @{ owner = 'foreman-employee'; stage = $Stage
            guiAvailable = $available; activeHwnd = $gui.active.ToInt64(); focusHwnd = $gui.focus.ToInt64()
            focusPid = $focusPid; captureHwnd = $gui.capture.ToInt64(); menuHwnd = $gui.menu.ToInt64()
            activeOwnerHwnd = [RigarusForemanPopup]::GetWindow($gui.active, 4).ToInt64()
            save = Get-UiaElementSnapshot $save; dirty = 'Not exposed by UIA' }
        Write-UiaChoiceTraceEvents $script:homeTrace $Stage
        $script:uiaLastOperation = $savedOperation
    }
    function Send-ForemanChoiceKeys([string]$Keys) {
        if (-not $script:homeTrace) { & $originalKeys $Keys; return }
        Write-ForemanHomeBoundary ('before-' + $Keys)
        Write-UiaDiagnostic 'foreman-key-request' @{ owner = 'foreman-employee'; key = $Keys; stage = 'before' }
        & $originalKeys $Keys
        Write-UiaDiagnostic 'foreman-key-request' @{ owner = 'foreman-employee'; key = $Keys; stage = 'delivered-to-input-queue' }
        Write-ForemanHomeBoundary ('after-' + $Keys)
    }
    function Select-ForemanField($Window, [string]$Id, [int]$Index) {
        if ($Id -ne 'foreman-employee') { & $originalSelect $Window $Id $Index; return }
        $script:homeWindow = $Window; $script:homeTimer = [Diagnostics.Stopwatch]::StartNew()
        $script:homeTrace = $null; $inputTrace = $null
        try {
            $control = Find-Control $Window $automationId $Id
            $script:homeTrace = [RigarusChoiceTrace]::new($control, $script:uiaOwnedHandle, $process.Id, $Id)
            $inputTrace = [RigarusOwnedInputTrace]::new($script:uiaOwnedHandle, $process.Id)
            Write-UiaDiagnostic 'foreman-target' @{ owner = $Id; targetIndex = $Index; stage = 'before-selection' }
            Write-ForemanHomeBoundary 'before-focus'
            & $originalSelect $Window $Id $Index
        }
        finally {
            try { Write-ForemanHomeBoundary 'selection-finished' }
            catch { Write-UiaDiagnostic 'foreman-observer-error' @{ owner = 'foreman-employee'; chain = @(Get-UiaExceptionChain $_.Exception) } }
            if ($script:homeTrace) { $script:homeTrace.Dispose(); Write-UiaChoiceTraceEvents $script:homeTrace 'finished' }
            if ($inputTrace) {
                $inputTrace.Dispose()
                foreach ($event in $inputTrace.Drain()) {
                    Write-UiaDiagnostic 'owned-os-key' @{ owner = 'foreman-employee'; elapsedMs = $event.Ms
                        hwnd = $event.Hwnd; keyboardLayout = $event.Layout; message = $event.Message
                        vk = $event.Vk; scan = $event.Scan; flags = $event.Flags; nativeTime = $event.NativeTime
                        shift = $event.Shift; control = $event.Control; alt = $event.Alt }
                }
                Write-UiaDiagnostic 'owned-os-key-end' @{ owner = 'foreman-employee'; dropped = $inputTrace.Dropped }
            }
            $script:homeTrace = $null
        }
    }
}
try {
    $process = Start-Dashboard; $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    Invoke-AcceptanceTour -Mode Regression -TimeoutSeconds $waits.GuiTimeoutSeconds -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { param($label) Invoke-AcceptanceTourButton $window $process $label }
    # Real native setup and exact official A/save -> B/unsaved-cancel -> B/save
    # -> invalidate B -> Unassigned/save -> A/save, not seeded appointment proof.
    Test-Crews $window
    Test-Foremen $window
    $before = Get-SyntheticAssignmentDigest
    [IO.File]::WriteAllText((Join-Path $root 'probe-before-final-reopen.txt'), $before)
    Close-Dashboard $process
    $process.Dispose(); $sidecar.Dispose(); $process = $null; $sidecar = $null
    $process = Start-Dashboard; $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    Invoke-AcceptanceTour -Mode Regression -Retained -TimeoutSeconds $waits.GuiTimeoutSeconds -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { throw 'Retained tour must not activate a preference.' }
    Open-SyntheticForeman $window
    Assert-TableColumn $window 'Foreman change records' 2 @('Synthetic Foreman A (#1)', 'Unassigned', 'Synthetic Foreman B (#2)', 'Synthetic Foreman A (#1)')
    if ((Get-SyntheticAssignmentDigest) -cne $before) { throw 'Final Foreman reopen changed SQLite.' }
    [IO.File]::WriteAllText((Join-Path $root 'probe-after-final-reopen.txt'), (Get-SyntheticAssignmentDigest))
    Close-Dashboard $process
    Write-AcceptanceEvent 'PASS' 'foreman-home' $timer 0 'nativeSetup=true history=4 reopened=true'
}
catch {
    Write-UiaFailure $_ $uiaLastOperation $window $uiaLastControl $uiaLastOption
    $exitCode = Get-AcceptanceExitCode $_ $phase $timer
}
finally {
    try {
        Stop-AcceptanceProcess $process 'desktop-cleanup' $waits.ExitTimeoutSeconds
        Stop-AcceptanceProcess $sidecar 'sidecar-cleanup' $waits.ExitTimeoutSeconds
    }
    finally { Restore-FixturePointer }
    Write-Host ('Synthetic profile retained: ' + $runRoot)
}
exit $exitCode
