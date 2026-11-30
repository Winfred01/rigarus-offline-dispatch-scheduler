$ErrorActionPreference='Stop'
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes,WindowsBase
. (Join-Path $PSScriptRoot 'TauriUiaDiagnostics.ps1')
. (Join-Path $PSScriptRoot 'TauriUiaChoiceTrace.ps1')
$folder=Join-Path ([IO.Path]::GetTempPath()) ('rigarus-choice-trace-'+[guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $folder | Out-Null
$uiaDiagnosticLog=Join-Path $folder 'synthetic.jsonl'
try{
    $nodes=@{}
    foreach($id in @('working-owner','working-scope','working-date')){
        $value=switch($id){'working-owner'{'SYN-14-UI'} 'working-scope'{'Project'} 'working-date'{'2026-12-31'}}
        $node=[pscustomobject]@{id=$id;value=$value}
        $node|Add-Member ScriptMethod GetCurrentPropertyValue {param($p)
            if($p -eq [Windows.Automation.AutomationElement]::AutomationIdProperty){$this.id}
            elseif($p -eq [Windows.Automation.AutomationElement]::ControlTypeProperty){[Windows.Automation.ControlType]::ComboBox}
            else{''}
        }
        $node|Add-Member ScriptMethod GetRuntimeId {@(1,2,3)}
        $node|Add-Member ScriptMethod GetSupportedPatterns {@([Windows.Automation.ValuePattern]::Pattern)}
        $node|Add-Member ScriptMethod TryGetCurrentPattern {param($p,$result)
            if($p -eq [Windows.Automation.ValuePattern]::Pattern){$result.Value=[pscustomobject]@{Current=[pscustomobject]@{Value=$this.value}};return $true};$false
        }
        $nodes[$id]=$node
    }
    $win=[pscustomobject]@{nodes=$nodes}
    $win|Add-Member ScriptMethod FindFirst {param($s,$c) $this.nodes[[string]$c.Value]}
    & {
        function Get-UiaFocusedElement {$null}
        $script:uiaLastOperation='tour:Skip';$script:uiaLastControl=$null
        Write-UiaProjectBoundary 'before-text' $win $nodes['working-owner'] ([Diagnostics.Stopwatch]::StartNew())
    }
    $context=(Get-Content $uiaDiagnosticLog -Tail 1 | ConvertFrom-Json).data
    if($context.owner -cne 'working-owner' -or $context.'working-scope'.value -cne 'Project' -or $context.'working-date'.value -cne '2026-12-31'){
        throw 'Project owner/scope/date lost or attributed to a previous tour action.'
    }
    if($context.'working-scope'.ControlType -cne 'ControlType.ComboBox'){throw 'Snapshot lost actual UIA control type.'}
    Write-Host 'PASS: choice trace exact current owner/scope/date'
    $win.nodes=@{}
    & {function Get-UiaFocusedElement {$null}; Write-UiaProjectBoundary 'missing' $win $null ([Diagnostics.Stopwatch]::StartNew())}
    $context=(Get-Content $uiaDiagnosticLog -Tail 1 | ConvertFrom-Json).data
    if($context.'working-scope'.present -or $context.'working-date'.present){throw 'Missing context reused old state.'}
    Write-Host 'PASS: choice trace missing context stays missing'
    Initialize-UiaChoiceTrace
    $rejected=$false
    try{$null=[RigarusChoiceTrace]::new($null,[IntPtr]::Zero,$PID,'working-owner')}
    catch{if($_.Exception.ToString() -notmatch 'Choice observer owner mismatch'){throw};$rejected=$true}
    if(-not $rejected){throw 'Observer accepted unowned window.'}
    Write-Host 'PASS: choice trace refuses unowned HWND before event registration'
}
finally{
    if((Split-Path -Parent $folder) -ne [IO.Path]::GetTempPath().TrimEnd('\') -or (Split-Path -Leaf $folder) -notmatch '^rigarus-choice-trace-[a-f0-9]{32}$'){throw 'Unsafe tool fixture cleanup'}
    Remove-Item -LiteralPath $folder -Recurse -Force
}
