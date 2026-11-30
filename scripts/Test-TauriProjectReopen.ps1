param(
    [Parameter(Mandatory=$true)][string]$Executable,
    [Parameter(Mandatory=$true)][string]$DiagnosticLog,
    [Parameter(Mandatory=$true)][string]$UiaDiagnosticLog,
    [switch]$PreserveSyntheticProfile,
    [switch]$ObserveChoice,
    [switch]$SeededReadOnly,
    [switch]$ObserveInput,
    [ValidateRange(0,65535)][int]$RendererTracePort = 0,
    [ValidateSet('Current','LegacySendKeys','Unicode')][string]$ProjectInputStrategy = 'Current'
)
$ErrorActionPreference='Stop'
# Import function definitions only, never execute the full verifier's main flow.
$errors=$null;$tokens=$null
$ast=[Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'),[ref]$tokens,[ref]$errors)
if($errors.Count){throw 'Verifier parse failed.'}
foreach($f in $ast.EndBlock.Statements | Where-Object {$_ -is [Management.Automation.Language.FunctionDefinitionAst]}){
    Invoke-Expression $f.Extent.Text
}
foreach($file in @('TauriAcceptanceSupport.ps1','TauriUiaDiagnostics.ps1','TauriSqliteSnapshot.ps1','TauriGuidedTour.ps1','TauriUiaChoiceTrace.ps1')){. (Join-Path $PSScriptRoot $file)}
. (Join-Path $PSScriptRoot 'TauriOwnedInputTrace.ps1')
. (Join-Path $PSScriptRoot 'TauriProjectUnicode.ps1')
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
Initialize-ProjectUnicodeInput
$Executable=(Resolve-Path -LiteralPath $Executable).Path
$waits=Get-AcceptanceWaits 'Default' @{}
$acceptanceLog=Get-AcceptanceLogPath $DiagnosticLog
$uiaDiagnosticLog=Get-AcceptanceLogPath $UiaDiagnosticLog
$IncludeAssignments=$true;$IncludeForemen=$false
$name=[Windows.Automation.AutomationElement]::NameProperty
$automationId=[Windows.Automation.AutomationElement]::AutomationIdProperty
$valuePattern=[Windows.Automation.ValuePattern]::Pattern
$runRoot=Join-Path ([IO.Path]::GetTempPath()) ('rigarus-tauri-smoke-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $runRoot | Out-Null
$root=$runRoot;$process=$null;$sidecar=$null;$window=$null;$exitCode=0
$timer=[Diagnostics.Stopwatch]::StartNew();$phase='project-reopen-probe'
$uiaLastOperation='probe:startup';$uiaLastControl=$null;$uiaLastOption=$null
if($RendererTracePort){
    if(-not $SeededReadOnly){throw 'Renderer observation requires the new synthetic seeded fixture.'}
    if($RendererTracePort -lt 1024){throw 'Diagnostic loopback port must be unprivileged.'}
    $dashboardBody=${function:Start-Dashboard}.ToString()
    $old="'--force-renderer-accessibility'"
    $replacement="('--force-renderer-accessibility --remote-debugging-address=127.0.0.1 --remote-debugging-port={0}' -f `$RendererTracePort)"
    if(-not $dashboardBody.Contains($old)){throw 'Diagnostic launch contract changed.'}
    ${function:Start-Dashboard}=[scriptblock]::Create($dashboardBody.Replace($old,$replacement))
}
$originalButton=${function:Invoke-Button}
function Invoke-Button($Window,[string]$Label){
    # A later setup failure must not inherit an earlier choice/tour owner.
    $script:uiaLastOperation='button:'+$Label;$script:uiaLastControl=$null;$script:uiaLastOption=$null
    & $originalButton $Window $Label
}

if($ObserveChoice){
    Initialize-UiaChoiceTrace
    $originalSelect=${function:Select-WorkingProject}
    $originalWait=${function:Wait-WorkingProjectState}
    $originalKeys=${function:Send-WorkingProjectKeys}
    function Wait-WorkingProjectState($Window,$Context,$Timer,$Stage,$ProjectStateProbe){
        Write-UiaProjectBoundary ('before-'+$Stage) $Window $Context.control $Timer
        & $originalWait $Window $Context $Timer $Stage $ProjectStateProbe
        Write-UiaProjectBoundary ('after-'+$Stage) $Window $Context.control $Timer
        Write-UiaChoiceTraceEvents $script:choiceTrace $Stage
    }
    function Send-WorkingProjectKeys([string]$Keys){
        Write-UiaDiagnostic 'choice-key-boundary' @{owner='working-owner';stage='before-send';keys=$Keys}
        & $originalKeys $Keys
        Write-UiaDiagnostic 'choice-key-boundary' @{owner='working-owner';stage='after-send';keys=$Keys}
        Write-UiaChoiceTraceEvents $script:choiceTrace 'after-send'
    }
    function Select-WorkingProject($Window,[string]$Owner){
        $control=Find-Control $Window $automationId 'working-owner'
        $script:choiceTrace=$null
        try{
            $script:choiceTrace=[RigarusChoiceTrace]::new($control,$script:uiaOwnedHandle,$process.Id,'working-owner')
            & $originalSelect $Window $Owner
        }
        finally{
            if($script:choiceTrace){
                try{$script:choiceTrace.Dispose()}finally{Write-UiaChoiceTraceEvents $script:choiceTrace 'finished'}
                Write-UiaDiagnostic 'choice-trace-end' @{owner='working-owner';dropped=$script:choiceTrace.Dropped}
            }
        }
    }
}

if($ObserveInput){
    Initialize-OwnedInputTrace
    $inputSelect=${function:Select-WorkingProject}
    function Select-WorkingProject($Window,[string]$Owner){
        $inputTrace=$null
        try{
            $inputTrace=[RigarusOwnedInputTrace]::new($script:uiaOwnedHandle,$process.Id)
            & $inputSelect $Window $Owner
        }
        finally{
            if($inputTrace){
                try{$inputTrace.Dispose()}finally{Write-OwnedInputTrace $inputTrace}
                Write-UiaDiagnostic 'owned-os-key-end' @{owner='working-owner';dropped=$inputTrace.Dropped}
            }
        }
    }
}

if($ProjectInputStrategy -eq 'Unicode'){
    Initialize-ProjectUnicodeInput
    $unicodeOriginalKeys=${function:Send-WorkingProjectKeys}
    function Send-WorkingProjectKeys([string]$Keys){
        if($Keys -ceq 'SYN-14-UI'){
            Write-UiaDiagnostic 'project-input-strategy' @{strategy='Unicode';senderLayout=[RigarusProjectUnicode]::GetKeyboardLayout(0).ToInt64()}
            [RigarusProjectUnicode]::Send($script:uiaOwnedHandle,$process.Id,$Keys)
        }else{& $unicodeOriginalKeys $Keys}
    }
}
if($ProjectInputStrategy -eq 'LegacySendKeys'){
    function Send-WorkingProjectKeys([string]$Keys){
        Add-Type -AssemblyName System.Windows.Forms
        [Windows.Forms.SendKeys]::SendWait($Keys)
    }
}

try{
    if($SeededReadOnly){
        $backend=Join-Path (Split-Path -Parent $PSScriptRoot) 'src/Rigarus.Backend'
        & (Join-Path $backend '.venv/Scripts/python.exe') (Join-Path $backend 'tests/project_choice_fixture.py') $root
        if($LASTEXITCODE){throw 'Synthetic seeded fixture preparation failed.'}
    }
    $process=Start-Dashboard;$window=Get-DashboardWindow $process;$sidecar=Wait-For 'sidecar-process' {Get-Sidecar $process}
    Invoke-AcceptanceTour -Mode Regression -TimeoutSeconds 30 -Observe {Get-AcceptanceTourObservation $window $process} -Activate {param($label) Invoke-AcceptanceTourButton $window $process $label}
    $label='SYN-14-UI '+[char]0x00B7+' Synthetic scheduling site'
    if(-not $SeededReadOnly){
    Invoke-Button $window 'Crews';Invoke-Button $window 'New crew';Set-Field $window 'crew-name' 'Synthetic Probe Crew';Invoke-Button $window 'Save crew'
    Find-Control $window $name 'Crew saved.' | Out-Null
    Invoke-Button $window 'Employees';Invoke-Button $window 'New employee';Set-Field $window 'employee-name' 'Synthetic Probe Employee'
    Select-AssignmentChoice $window 'employee-home-crew' '' 'Synthetic Probe Crew (Civil #1)'
    Select-AssignmentChoice $window 'employee-skill' '' '1'
    Invoke-Button $window 'Save employee';Find-Control $window $name 'Employee saved.' | Out-Null
    Invoke-Button $window 'Projects';Invoke-Button $window 'Bulk Add Projects'
    $lines=@('Project Number,Site ID,Site Name')+@(1..100 | ForEach-Object {'SYN-WEEK-'+$_.ToString('000')+','+$_.ToString('0000')+',Synthetic scale '+$_})
    Set-Field $window 'bulk-text' ($lines -join "`n");Invoke-Button $window 'Preview projects';Invoke-Button $window 'Confirm 100 projects'
    Find-Control $window $name 'SYN-WEEK-001' -Button | Out-Null
    Invoke-Button $window 'New project';Set-Field $window 'job_number' 'SYN-14-UI';Set-Field $window 'site_id' '0014';Set-Field $window 'site_name' 'Synthetic scheduling site'
    Invoke-Button $window 'Add work item';Select-AssignmentChoice $window 'type-0' '' 'Civil';Invoke-Button $window 'Save project'
    Find-Control $window $name 'Project work items' | Out-Null
    Open-SyntheticWorkingCalendar $window 'Project' $label
    Invoke-Button $window 'Record working dates';Set-Field $window 'working-start' '2026-12-31';Set-Field $window 'working-end' '2027-01-01'
    Invoke-Button $window 'Save working dates';Find-Control $window $name '2027-01-01 PM: Can work' -Button | Out-Null
    }
    $before=Get-SyntheticAssignmentDigest
    Set-Content -LiteralPath (Join-Path $root 'probe-before-digest.txt') -Value $before
    Close-Dashboard $process;$process.Dispose();$sidecar.Dispose();$process=$null;$sidecar=$null
    $process=Start-Dashboard;$window=Get-DashboardWindow $process;$sidecar=Wait-For 'sidecar-process' {Get-Sidecar $process}
    Invoke-AcceptanceTour -Mode Regression -Retained -TimeoutSeconds 30 -Observe {Get-AcceptanceTourObservation $window $process} -Activate {throw 'Retained tour must not dispatch.'}
    Invoke-Button $window 'Schedule';Invoke-Button $window 'Employee Week'
    Select-AssignmentChoice $window 'employee-week-person' '' 'Synthetic Probe Employee (#1)'
    Find-Control $window $name 'No actual assignments for this employee this week.' | Out-Null
    Open-SyntheticWorkingCalendar $window 'Project' $label
    Find-Control $window $name '2027-01-01 PM: Can work' -Button | Out-Null
    if((Get-SyntheticAssignmentDigest) -cne $before){throw 'Read-only reopen/handoff changed complete logical data.'}
    Write-AcceptanceEvent 'PASS' 'reduced-project-reopen' $timer 0 'employeeWeek=handoff target=exactAndCollapsed calendar=preserved logical=unchanged'
    Close-Dashboard $process
}
catch{Write-UiaFailure $_ $uiaLastOperation $window $uiaLastControl $uiaLastOption;$exitCode=Get-AcceptanceExitCode $_ $phase $timer}
finally{
    Stop-AcceptanceProcess $process 'desktop-cleanup' 12;Stop-AcceptanceProcess $sidecar 'sidecar-cleanup' 12
    Write-Host ('Synthetic profile retained: '+$root)
    Write-AcceptanceEvent 'INFO' 'synthetic-profile-retained' $timer 0 ('profile='+(Split-Path -Leaf $root))
}
exit $exitCode
