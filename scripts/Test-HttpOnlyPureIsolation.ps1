# Adversarial source strings are inspected, never invoked. No live artifacts import.
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
. (Join-Path $PSScriptRoot 'HttpOnlyPureTestHarness.ps1')
$sources=@{}
foreach($file in @('Collect-CimEvidenceOnce.ps1','ApprovalHttpOnlyProcedure.ps1','ApprovalHttpOnlyEvidence.ps1','Test-ApprovalHttpOnlyReadiness.ps1')){$sources[$file]=[IO.File]::ReadAllText((Join-Path $PSScriptRoot $file),[Text.UTF8Encoding]::new($false,$true))}
$variants=[ordered]@{
    UnqualifiedWeb=@('Invoke-WebRequest -Uri "https://example.invalid"','PURE_COMMAND_REFUSED')
    QualifiedWeb=@('Microsoft.PowerShell.Utility\Invoke-WebRequest -Uri "https://example.invalid"','PURE_COMMAND_REFUSED')
    QualifiedRest=@('Microsoft.PowerShell.Utility\Invoke-RestMethod -Uri "https://example.invalid"','PURE_COMMAND_REFUSED')
    Import=@('Import-Module Microsoft.PowerShell.Utility','PURE_COMMAND_REFUSED')
    HttpClient=@('[Net.Http.HttpClient]::new()','PURE_TYPE_REFUSED')
    FileRead=@('[IO.File]::ReadAllText("SYNTHETIC")','PURE_TYPE_REFUSED')
    DotSource=@('. "SYNTHETIC.ps1"','PURE_DOT_SOURCE_REFUSED')
    Child=@('pwsh -NoProfile','PURE_COMMAND_REFUSED')
    DynamicCommand=@('$escape="Invoke-WebRequest"; &$escape','PURE_DYNAMIC_COMMAND_REFUSED')
    DynamicMember=@('$name="Send";$object.$name()','PURE_DYNAMIC_MEMBER_REFUSED')
    AutoLoadOverride=@('$PSModuleAutoLoadingPreference="All"','PURE_ISOLATION_WRITE_REFUSED')
}
$cases=[Collections.Generic.List[object]]::new()
foreach($entry in $variants.GetEnumerator()){
    $candidate=$sources.Clone()
    $candidate['Test-ApprovalHttpOnlyReadiness.ps1']=$sources['Test-ApprovalHttpOnlyReadiness.ps1'].Replace('$fail=@',($entry.Value[0]+"`n"+'$fail=@'))
    $reason='NotObserved'
    try{$null=Invoke-HttpOnlyPureTests -SourceTexts $candidate}catch{$reason=$_.Exception.Message}
    $passed=$reason.StartsWith($entry.Value[1],[StringComparison]::Ordinal)
    $cases.Add(@{Name=$entry.Key;Result=$(if($passed){'PASS'}else{'FAIL'});PreExecutionRefusal=$passed})
}
$fail=@($cases|Where-Object Result -eq FAIL)
@{Suite='HTTP-Only-PreExecution-Isolation';Tests=$cases.Count;PASS=$cases.Count-$fail.Count;FAIL=$fail.Count;SKIP=0;Cases=$cases.ToArray();InjectedBodiesExecuted=$false}|ConvertTo-Json -Depth 5
if($fail.Count){exit 1}
