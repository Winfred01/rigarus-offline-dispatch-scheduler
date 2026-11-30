# Integration contracts only: no real OS input, Save, app launch or SQLite writes.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes
. (Join-Path $PSScriptRoot 'TauriAcceptanceSupport.ps1')
. (Join-Path $PSScriptRoot 'TauriProjectUnicode.ps1')
. (Join-Path $PSScriptRoot 'TauriFixtureKeys.ps1')
. (Join-Path $PSScriptRoot 'TauriForemanChoice.ps1')
Initialize-ProjectUnicodeInput
Initialize-FixtureKeys
$tokens=$null; $parseErrors=$null
$ast=[Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'Test-TauriDesktop.ps1'),[ref]$tokens,[ref]$parseErrors)
if($parseErrors.Count){throw 'Integrated official verifier parse failed.'}
$functions=@($ast.EndBlock.Statements | Where-Object {$_ -is [Management.Automation.Language.FunctionDefinitionAst]})
if(@($functions | Group-Object Name | Where-Object Count -ne 1).Count){throw 'Duplicate official top-level functions.'}
function Official-Function([string]$Name) {
    $found=@($functions | Where-Object Name -ceq $Name)
    if($found.Count -ne 1){throw 'Missing integrated official function.'}
    $found[0].Extent.Text
}
$project=Official-Function 'Send-WorkingProjectKeys'
if($project -notmatch 'if\s*\(\s*\$Keys\s+-ceq\s+''SYN-14-UI''\s*\)' -or
   $project -notmatch '\[RigarusProjectUnicode\]::Send\(' -or $project -match 'Send-FixtureNavigation') {
    throw 'Project literal lost its independent Unicode route.'
}
# Require return before the legacy fallback; do not invoke a real OS Send.
if($project.IndexOf('return') -gt $project.IndexOf('[Windows.Forms.SendKeys]') -or $project.IndexOf('return') -lt 0){throw 'Project literal falls through into virtual-key text.'}
Write-Host 'PASS: integrated Project Unicode route cannot fall through'
$u=[RigarusProjectUnicode]::Packets('SYN-14-UI'); $n=[RigarusFixtureKeys]::Pack(0x28)
if($u.Length -ne 18 -or $u[0].data.keyboard.vk -ne 0 -or $u[0].data.keyboard.flags -ne 4 -or
   $n.Length -ne 2 -or $n[0].data.key.vk -ne 0x28 -or $n[0].data.key.flags -ne 1){throw 'Native protocols collide or use wrong packets.'}
Write-Host 'PASS: both native types coexist with distinct packet contracts'
& {
    $script:routed=[Collections.Generic.List[string]]::new()
    function Select-ForemanField($Window,[string]$Id,[int]$Index){$script:routed.Add($Id+':'+$Index)}
    function Invoke-Button {throw 'Routing contract must never Save.'}
    . ([scriptblock]::Create((Official-Function 'Select-FieldIndex')))
    foreach($id in @('employee-home-crew','employee-skill','crew-type','foreman-employee','employee-active','employee-foreman-eligible')) {
        $before=$script:routed.Count; Select-FieldIndex $null $id 1
        if($script:routed.Count -ne $before+1 -or $script:routed[$before] -cne ($id+':1')){throw 'Employee/Crew/Foreman lost exact navigation route.'}
    }
}
Write-Host 'PASS: six exact-choice fields preserve one routing action and no Save'
& {
    $sent=[Collections.Generic.List[string]]::new()
    function Send-FixtureNavigation([string]$Keys){$sent.Add($Keys)}
    Send-ForemanChoiceKeys '{HOME}'; Send-ForemanChoiceKeys '{DOWN}'; Send-ForemanChoiceKeys '{ENTER}'
    if(($sent -join ',') -cne '{HOME},{DOWN},{ENTER}'){throw 'Foreman navigation was replaced by Project typeahead.'}
}
Write-Host 'PASS: Foreman keeps navigation transport separate from Project literal'
$defaults=Get-AcceptanceWaits 'Default' @{}
if($defaults.GuiTimeoutSeconds -ne 30 -or $defaults.ExitTimeoutSeconds -ne 12){throw 'Integrated default budgets changed.'}
$required=@('Executable','RequireOffline','IncludeProjects','IncludeProjectValidation','IncludeProjectSorting','IncludeBulkProjects','IncludeCrews','IncludeForemen','IncludeAssignments','IncludeMultiDay','IncludeStaffing','IncludeAvailability','IncludeEmployeeWeek','IncludeWorkingCalendars','ReproduceCrewChoice','PreserveSyntheticProfile','ObserveEmployeeFailure','TourMode','Profile','GuiTimeoutSeconds','ExitTimeoutSeconds','DiagnosticLog','UiaDiagnosticLog')
$actual=@($ast.ParamBlock.Parameters | ForEach-Object {$_.Name.VariablePath.UserPath})
if(@($required | Where-Object {$_ -cnotin $actual}).Count){throw 'Existing verifier parameter lost.'}
Write-Host 'PASS: integrated original parameters and30/12 budgets preserved'
$source=$ast.Extent.Text
foreach($helper in @('TauriProjectUnicode.ps1','TauriFixtureKeys.ps1','TauriForemanChoice.ps1')) {
    if(-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot $helper)) -or $source -notmatch [regex]::Escape(". (Join-Path `$PSScriptRoot '"+$helper+"')")){throw 'Integrated helper missing/not imported.'}
}
$firstLaunch=$source.IndexOf('    $process = Start-Dashboard')
foreach($init in @('    Initialize-ProjectUnicodeInput','    Initialize-FixtureKeys')) {
    if($source.IndexOf($init) -lt 0 -or $source.IndexOf($init) -gt $firstLaunch){throw 'Input initialization moved into dropdown timing.'}
}
Write-Host 'PASS: helper imports and pre-launch preparation preserved'
# Run real existing negative/positive protocol and kit contracts with both types loaded.
foreach($harness in @('Test-TauriProjectUnicodeHarness.ps1','Test-TauriFixtureKeysHarness.ps1','Test-TauriProjectChoiceHarness.ps1','Test-TauriForemanChoiceHarness.ps1','Test-TauriUiaHarness.ps1')) {
    & (Join-Path $PSScriptRoot $harness)
}
Write-Host 'PASS: dual-protocol integration and existing fail-closed contracts'
