# Definitions only. Real IO is reachable only from a separately approved operator.
function ConvertTo-HttpOnlyEvidenceBytes {
    param([string]$Name,[Collections.IDictionary]$Payload)
    $limit=0;$allowed=@()
    if($Name -ceq 'context.json'){$limit=4096;$allowed=@('Format','Environment','OverridesAbsent','PathChecks')}
    elseif($Name -ceq 'eligibility.json'){$limit=8192;$allowed=@('Format','SourceCommit','CheckoutCommit','SourceRootHash','CollectorHash','SafeHash','OperatorHash','EvidenceHash','UtilityHash','OwnerApprovalId','Qualified')}
    elseif($Name -cmatch '^get-(0[1-9]|1[0-2])\.json$'){$limit=4096;$allowed=@('Sequence','HttpRequestStage','ApprovalPhase','Page','Outcome','HttpStatusCode','Diagnostic','ElapsedMilliseconds')}
    elseif($Name -ceq 'result.json'){$limit=16384;$allowed=@('Format','Status','Stage','PrimaryExceptionType','Diagnostic','RequestCount','PhaseCounts','AttemptConsumed','CleanupComplete','FinalSaved','SecondaryTypes','migration_allowed','preparation_allowed','verified_quiescent')}
    elseif($Name -ceq 'hashes.json'){$limit=8192;$allowed=@('Format','Files')}
    else{throw 'HTTP_EVIDENCE_NAME'}
    if($null -eq $Payload -or $Payload.Count -ne $allowed.Count){throw 'HTTP_EVIDENCE_FIELDS'}
    foreach($key in $Payload.Keys){if($key -isnot [string] -or $key -cnotin $allowed){throw 'HTTP_EVIDENCE_FIELDS'}}
    if($Name -ceq 'context.json'){
        if($Payload.Format -cne 'http-only-context-v1' -or $Payload.Environment -cne 'Windows11-x64-build26200-PowerShell7.6.9-Core-FullLanguage-.NET10.0.14-NonAdmin-workspace' -or $Payload.OverridesAbsent -cne $true -or $Payload.PathChecks -cne $true){throw 'HTTP_EVIDENCE_CONTEXT'}
    }elseif($Name -ceq 'eligibility.json'){
        if($Payload.Format -cne 'http-only-eligibility-v1' -or $Payload.Qualified -cne $true -or $Payload.SourceCommit -cnotmatch '^[a-f0-9]{40}$' -or $Payload.CheckoutCommit -cnotmatch '^[a-f0-9]{40}$' -or $Payload.OwnerApprovalId -cnotmatch '^[1-9][0-9]{9,19}$'){throw 'HTTP_EVIDENCE_IDENTITY'}
        foreach($key in @('SourceRootHash','CollectorHash','SafeHash','OperatorHash','EvidenceHash','UtilityHash')){if($Payload[$key] -cnotmatch '^[a-f0-9]{64}$'){throw 'HTTP_EVIDENCE_HASH'}}
    }elseif($Name.StartsWith('get-',[StringComparison]::Ordinal)){
        if($Payload.Sequence -isnot [int] -or $Payload.Sequence -lt 1 -or $Payload.Sequence -gt 12 -or $Name -cne ('get-{0:D2}.json' -f $Payload.Sequence) -or $Payload.HttpRequestStage -cnotin @('OwnerCommentGet','IssueCommentsPageGet') -or $Payload.ApprovalPhase -cnotin @('Initial','Revalidate') -or $Payload.Outcome -cnotin @('Parsed','Failed','OverBudget')){throw 'HTTP_EVIDENCE_REQUEST'}
        if($Payload.Page -cne 'NotObserved' -and ($Payload.Page -isnot [int] -or $Payload.Page -lt 1 -or $Payload.Page -gt 5)){throw 'HTTP_EVIDENCE_PAGE'}
        if($Payload.HttpStatusCode -cnotin @('NotObserved','Unreadable') -and ($Payload.HttpStatusCode -isnot [int] -or $Payload.HttpStatusCode -lt 100 -or $Payload.HttpStatusCode -gt 599)){throw 'HTTP_EVIDENCE_STATUS'}
        if($Payload.ElapsedMilliseconds -cnotin @('NotObserved','Unreadable') -and ($Payload.ElapsedMilliseconds -isnot [long] -or $Payload.ElapsedMilliseconds -lt 0)){throw 'HTTP_EVIDENCE_ELAPSED'}
    }elseif($Name -ceq 'result.json'){
        if($Payload.Format -cne 'http-only-result-v1' -or $Payload.Status -cnotin @('Blocked','Incomplete','Completed') -or $Payload.Stage -cnotin @('Admission','Preflight','Reserve','Evidence','Initial','Revalidate','Cleanup','Complete')){throw 'HTTP_EVIDENCE_RESULT'}
        if($Payload.RequestCount -isnot [int] -or $Payload.RequestCount -lt 0 -or $Payload.RequestCount -gt 12 -or $Payload.PrimaryExceptionType -cnotmatch '^[A-Za-z][A-Za-z0-9_.]{0,79}$'){throw 'HTTP_EVIDENCE_RESULT'}
        if($Payload.PhaseCounts -isnot [Collections.IDictionary] -or $Payload.PhaseCounts.Count -ne 2){throw 'HTTP_EVIDENCE_COUNTS'}
        foreach($key in @('Initial','Revalidate')){if(-not $Payload.PhaseCounts.Contains($key) -or $Payload.PhaseCounts[$key] -isnot [int] -or $Payload.PhaseCounts[$key] -lt 0 -or $Payload.PhaseCounts[$key] -gt 6){throw 'HTTP_EVIDENCE_COUNTS'}}
        foreach($key in @('AttemptConsumed','FinalSaved','migration_allowed','preparation_allowed','verified_quiescent')){if($Payload[$key] -isnot [bool]){throw 'HTTP_EVIDENCE_BOOL'}}
        if($Payload.migration_allowed -or $Payload.preparation_allowed -or $Payload.verified_quiescent){throw 'HTTP_EVIDENCE_GATE'}
        if($Payload.CleanupComplete -isnot [bool] -and $Payload.CleanupComplete -cnotin @('NotObserved','Unreadable')){throw 'HTTP_EVIDENCE_CLEANUP'}
        if(@($Payload.SecondaryTypes).Count -gt 4){throw 'HTTP_EVIDENCE_SECONDARY'}
        foreach($value in @($Payload.SecondaryTypes)){if($value -isnot [string] -or $value -cnotmatch '^[A-Za-z][A-Za-z0-9_.]{0,79}$'){throw 'HTTP_EVIDENCE_SECONDARY'}}
    }else{
        if($Payload.Format -cne 'http-only-hashes-v1' -or $Payload.Files -isnot [Collections.IDictionary] -or $Payload.Files.Count -gt 15){throw 'HTTP_EVIDENCE_MANIFEST'}
        foreach($entry in $Payload.Files.GetEnumerator()){if($entry.Key -cnotmatch '^(eligibility|context|result|get-(0[1-9]|1[0-2]))\.json$' -or $entry.Value -cnotmatch '^[a-f0-9]{64}$'){throw 'HTTP_EVIDENCE_MANIFEST'}}
    }
    if($Payload.Contains('Diagnostic') -and $Payload.Diagnostic -cne 'NotObserved'){
        $copy=[ordered]@{};foreach($key in $Payload.Keys){$copy[$key]=$Payload[$key]}
        $copy.Diagnostic=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $Payload.Diagnostic
        $Payload=$copy
    }
    $json=ConvertTo-Json -InputObject $Payload -Depth 8 -Compress -ErrorAction Stop
    $bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes($json)
    if($bytes.Length -gt $limit){throw 'HTTP_EVIDENCE_SIZE'}
    return ,$bytes
}

function New-HttpOnlyEvidenceStore {
    param([Collections.IDictionary]$IO)
    return [pscustomobject]@{IO=$IO;Hashes=[ordered]@{};Failed=$false}
}
function Write-HttpOnlyEvidence {
    param($Store,[string]$Name,[Collections.IDictionary]$Payload)
    try{
        if($Store.Hashes.Contains($Name)){throw 'HTTP_EVIDENCE_DUPLICATE'}
        $bytes=ConvertTo-HttpOnlyEvidenceBytes -Name $Name -Payload $Payload
        if((&$Store.IO.WriteNew $Name $bytes) -cne $true){throw 'HTTP_EVIDENCE_WRITE'}
        $back=&$Store.IO.Read $Name
        if($back -isnot [byte[]] -or -not [Linq.Enumerable]::SequenceEqual[byte]($bytes,$back)){throw 'HTTP_EVIDENCE_READBACK'}
        $Store.Hashes[$Name]=[Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($back)).ToLowerInvariant()
        return $true
    }catch{$Store.Failed=$true;throw}
}
function Complete-HttpOnlyEvidence {
    param($Store)
    if($Store.Failed){throw 'HTTP_EVIDENCE_PARTIAL'}
    foreach($name in @('eligibility.json','context.json','result.json')){if(-not $Store.Hashes.Contains($name)){throw 'HTTP_EVIDENCE_MISSING'}}
    $manifest=[ordered]@{};foreach($entry in $Store.Hashes.GetEnumerator()){$manifest[$entry.Key]=$entry.Value}
    return Write-HttpOnlyEvidence -Store $Store -Name hashes.json -Payload @{Format='http-only-hashes-v1';Files=$manifest}
}
function Reserve-HttpOnlyEvidenceDirectory {
    param([string]$Directory)
    if('RigarusHttpOnlyNativeV1' -as [type]){throw 'HTTP_RESERVATION_TYPE_ALREADY_LOADED'}
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class RigarusHttpOnlyNativeV1 {
 [DllImport("kernel32.dll",CharSet=CharSet.Unicode,SetLastError=true)]
 [return:MarshalAs(UnmanagedType.Bool)]
 public static extern bool CreateDirectoryW(string path,IntPtr security);
}
'@
    if(-not [RigarusHttpOnlyNativeV1]::CreateDirectoryW($Directory,[IntPtr]::Zero)){throw 'HTTP_EVIDENCE_RESERVATION_REFUSED'}
    return $true
}
function New-HttpOnlyDiskIO {
    param([string]$Directory)
    $write={param($name,[byte[]]$bytes)
        Assert-HttpOnlyNormalPath -Path $Directory
        $path=Join-Path $Directory $name
        $file=[IO.File]::Open($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
        try{$file.Write($bytes,0,$bytes.Length);$file.Flush($true)}finally{$file.Dispose()}
        return $true
    }.GetNewClosure()
    $read={param($name) Assert-HttpOnlyNormalPath -Path $Directory;return ,[IO.File]::ReadAllBytes((Join-Path $Directory $name))}.GetNewClosure()
    return @{WriteNew=$write;Read=$read}
}
if($MyInvocation.InvocationName -ne '.'){throw 'HTTP_ONLY_EVIDENCE_DEFINITIONS_ONLY'}
