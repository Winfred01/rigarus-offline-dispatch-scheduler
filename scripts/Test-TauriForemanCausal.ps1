param(
    [Parameter(Mandatory = $true)][string]$Executable,
    [Parameter(Mandatory = $true)][string]$DiagnosticLog,
    [Parameter(Mandatory = $true)][string]$UiaDiagnosticLog,
    [switch]$PreserveSyntheticProfile,
    [ValidateSet('None', 'UIA', 'Renderer', 'Combined')][string]$Observer = 'None',
    [ValidateRange(0, 65535)][int]$RendererTracePort = 0,
    [ValidateSet('Unchanged', 'OverOption', 'Parked')][string]$Pointer = 'Unchanged'
)
$ErrorActionPreference = 'Stop'
$errors = $null; $tokens = $null
$ast = [Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'), [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'Official verifier parse failed.' }
foreach ($node in $ast.EndBlock.Statements | Where-Object { $_ -is [Management.Automation.Language.FunctionDefinitionAst] }) {
    . ([scriptblock]::Create($node.Extent.Text))
}
foreach ($file in @('TauriAcceptanceSupport.ps1', 'TauriUiaDiagnostics.ps1', 'TauriSqliteSnapshot.ps1',
        'TauriGuidedTour.ps1', 'TauriForemanChoice.ps1', 'TauriFixtureKeys.ps1', 'TauriProjectUnicode.ps1',
        'TauriUiaChoiceTrace.ps1', 'TauriOwnedInputTrace.ps1', 'TauriForemanNativeTrace.ps1')) {
    . (Join-Path $PSScriptRoot $file)
}
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
Initialize-FixtureKeys
Initialize-ProjectUnicodeInput
if ($Observer -in @('UIA', 'Combined')) { Initialize-UiaChoiceTrace }
if ($Observer -in @('Renderer', 'Combined')) { Initialize-OwnedInputTrace; Initialize-ForemanNativeTrace }
if (($Observer -in @('Renderer', 'Combined')) -ne ($RendererTracePort -ge 1024)) { throw 'Exact renderer mode/loopback port required.' }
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
$timer = [Diagnostics.Stopwatch]::StartNew(); $phase = 'foreman-causal'
$uiaLastOperation = 'foreman-causal:launch'; $uiaLastControl = $null; $uiaLastOption = $null
$originalPointer = $null
if ($Pointer -ne 'Unchanged' -and $Observer -ne 'Combined') { throw 'Pointer experiment requires exact Combined diagnostics.' }
if ($Observer -in @('Renderer', 'Combined')) {
    $body = ${function:Start-Dashboard}.ToString()
    $original = "'--force-renderer-accessibility'"
    if (-not $body.Contains($original)) { throw 'Diagnostic launch contract changed.' }
    $replacement = "('--force-renderer-accessibility --remote-debugging-address=127.0.0.1 --remote-debugging-port={0}' -f `$RendererTracePort)"
    ${function:Start-Dashboard} = [scriptblock]::Create($body.Replace($original, $replacement))
}
$originalButton = ${function:Invoke-Button}
function Invoke-Button($Window, [string]$Label) {
    $script:uiaLastOperation = 'button:' + $Label; $script:uiaLastControl = $null; $script:uiaLastOption = $null
    if ($Label -eq 'Save Foreman') { throw 'Causal read-only experiment must never Save.' }
    & $originalButton $Window $Label
}
$originalKeys = ${function:Send-ForemanChoiceKeys}
function Send-ForemanChoiceKeys([string]$Keys) {
    Write-UiaDiagnostic 'causal-key' @{ owner = 'foreman-employee'; choice = $script:choiceNumber
        stage = 'request'; key = $Keys; qpc = [Diagnostics.Stopwatch]::GetTimestamp(); utc = [DateTime]::UtcNow.ToString('o') }
    & $originalKeys $Keys
    Write-UiaDiagnostic 'causal-key' @{ owner = 'foreman-employee'; choice = $script:choiceNumber
        stage = 'queued'; key = $Keys; qpc = [Diagnostics.Stopwatch]::GetTimestamp(); utc = [DateTime]::UtcNow.ToString('o') }
}
try {
    $backend = Join-Path (Split-Path -Parent $PSScriptRoot) 'src/Rigarus.Backend'
    & (Join-Path $backend '.venv/Scripts/python.exe') (Join-Path $backend 'tests/foreman_choice_fixture.py') $root
    if ($LASTEXITCODE) { throw 'Causal fixture setup failed.' }
    Write-Host ('Causal profile: ' + $root)
    $before = Get-SyntheticAssignmentDigest
    [IO.File]::WriteAllText((Join-Path $root 'causal-before.txt'), $before)
    $process = Start-Dashboard; $window = Get-DashboardWindow $process
    $sidecar = Wait-For 'sidecar-process' { Get-Sidecar $process }
    if ($Pointer -ne 'Unchanged') {
        $transform = $window.GetCurrentPattern([Windows.Automation.TransformPattern]::Pattern)
        $transform.Move(338, 338)
        $position = $window.Current.BoundingRectangle
        if ($position.X -ne 338 -or $position.Y -ne 338 -or $position.Width -ne 1000 -or $position.Height -ne 720) { throw 'Controlled window position mismatch.' }
        $point = [RigarusForemanNativeTrace+POINT]::new()
        if (-not [RigarusForemanNativeTrace]::GetCursorPos([ref]$point)) { throw 'Cannot retain original pointer.' }
        $originalPointer = $point
        $targetX = if ($Pointer -eq 'OverOption') { 535 } else { 358 }
        $targetY = if ($Pointer -eq 'OverOption') { 806 } else { 350 }
        if (-not $position.Contains($targetX, $targetY)) { throw 'Pointer target outside exact owned window.' }
        if (-not [RigarusForemanNativeTrace]::SetCursorPos($targetX, $targetY)) { throw 'Owned pointer positioning failed.' }
        Write-UiaDiagnostic 'causal-pointer' @{ mode = $Pointer; x = $targetX; y = $targetY; window = Get-UiaElementSnapshot $window }
    }
    Invoke-AcceptanceTour -Mode Regression -TimeoutSeconds 30 -Observe {
        Get-AcceptanceTourObservation $window $process
    } -Activate { param($label) Invoke-AcceptanceTourButton $window $process $label }
    foreach ($script:choiceNumber in 1..2) {
        Write-UiaDiagnostic 'causal-phase' @{ choice = $choiceNumber; observer = $Observer
            frequency = [Diagnostics.Stopwatch]::Frequency; qpc = [Diagnostics.Stopwatch]::GetTimestamp(); utc = [DateTime]::UtcNow.ToString('o') }
        Open-SyntheticForeman $window
        Assert-TableColumn $window 'Foreman change records' 2 @('Synthetic Foreman A (#1)')
        $control = Find-Control $window $automationId 'foreman-employee'
        $t = [Diagnostics.Stopwatch]::StartNew()
        Write-UiaChoiceState 'causal-before' $window $control 'foreman-employee' $t
        $trace = $null; $inputTrace = $null; $nativeTrace = $null
        if ($Observer -eq 'UIA') { $trace = [RigarusChoiceTrace]::new($control, $script:uiaOwnedHandle, $process.Id, 'foreman-employee') }
        if ($Observer -in @('Renderer', 'Combined')) {
            $browser = @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$($process.Id) AND Name='msedgewebview2.exe'")
            $children = @($browser.ProcessId)
            foreach ($pidValue in @($browser.ProcessId)) {
                $children += @(Get-CimInstance Win32_Process -Filter "ParentProcessId=$pidValue AND Name='msedgewebview2.exe'" | Select-Object -ExpandProperty ProcessId)
            }
            $nativeTrace = [RigarusForemanNativeTrace]::new($script:uiaOwnedHandle, [uint32]$process.Id, [uint32[]]$children)
            $inputTrace = [RigarusOwnedInputTrace]::new($script:uiaOwnedHandle, $process.Id)
            [IO.File]::WriteAllText((Join-Path $root "causal-request-$choiceNumber.json"), (@{ pid = $process.Id; hwnd = $script:uiaOwnedHandle.ToInt64() } | ConvertTo-Json -Compress))
            Wait-AcceptanceProbe 'renderer-observer-ready' 10 { Test-Path -LiteralPath (Join-Path $root "causal-ready-$choiceNumber.json") } { 'owned-buffer-install' } | Out-Null
        }
        if ($Observer -eq 'Combined') { $trace = [RigarusChoiceTrace]::new($control, $script:uiaOwnedHandle, $process.Id, 'foreman-employee') }
        try { Select-ForemanField $window 'foreman-employee' 2 }
        finally {
            $savedOperation = $uiaLastOperation
            if ($trace) {
                $trace.Dispose(); Write-UiaChoiceTraceEvents $trace 'after-outcome'
                Write-UiaDiagnostic 'causal-uia-end' @{ dropped = $trace.Dropped; owner = 'foreman-employee'; choice = $choiceNumber }
            }
            if ($inputTrace) {
                $inputTrace.Dispose()
                foreach ($event in $inputTrace.Drain()) { Write-UiaDiagnostic 'causal-os-key' $event }
                $nativeTrace.Dispose()
                foreach ($event in $nativeTrace.Drain()) { Write-UiaDiagnostic 'causal-native-event' $event }
                Write-UiaDiagnostic 'causal-native-end' @{ keyDropped = $inputTrace.Dropped; nativeDropped = $nativeTrace.Dropped; choice = $choiceNumber }
                [IO.File]::WriteAllText((Join-Path $root "causal-done-$choiceNumber.json"), '{}')
                Wait-AcceptanceProbe 'renderer-observer-drained' 10 { Test-Path -LiteralPath (Join-Path $root "causal-drained-$choiceNumber.json") } { 'owned-buffer-drain' } | Out-Null
            }
            Write-UiaChoiceState 'causal-after' $window $control 'foreman-employee' $t
            $script:uiaLastOperation = $savedOperation
        }
        Invoke-Button $window 'Back to Crews'
    }
    if ((Get-SyntheticAssignmentDigest) -cne $before) { throw 'Unsaved choices changed SQLite.' }
    Close-Dashboard $process
    [IO.File]::WriteAllText((Join-Path $root 'causal-after.txt'), (Get-SyntheticAssignmentDigest))
    Write-AcceptanceEvent 'PASS' 'foreman-causal' $timer 0 'choices=2 save=0 seededHistory=1 noReadWrites=true'
}
catch {
    [IO.File]::WriteAllText((Join-Path $root 'causal-aborted.json'), '{}')
    Write-UiaFailure $_ $uiaLastOperation $window $uiaLastControl $uiaLastOption
    $exitCode = Get-AcceptanceExitCode $_ $phase $timer
}
finally {
    try {
        Stop-AcceptanceProcess $process 'desktop-cleanup' $waits.ExitTimeoutSeconds
        Stop-AcceptanceProcess $sidecar 'sidecar-cleanup' $waits.ExitTimeoutSeconds
    }
    finally {
        Restore-FixturePointer
        if ($null -ne $originalPointer) { [RigarusForemanNativeTrace]::SetCursorPos($originalPointer.x, $originalPointer.y) | Out-Null }
    }
    Write-Host ('Synthetic profile retained: ' + $runRoot)
}
exit $exitCode
