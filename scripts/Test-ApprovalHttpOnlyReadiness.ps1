# Reviewed cases run only in the capability-reduced test controller.
function Invoke-HttpOnlyReadinessCases {
$ErrorActionPreference='Stop'
Set-StrictMode -Version 3
function Assert-HIsolation {
    if($PSModuleAutoLoadingPreference -cne 'None'){throw 'PURE_AUTOLOAD_CHANGED'}
    if($ExecutionContext.SessionState.Applications.Count -or $ExecutionContext.SessionState.Scripts.Count){throw 'PURE_EXTERNAL_COMMAND_ACCESS'}
    foreach($name in @('Invoke-WebRequest','Microsoft.PowerShell.Utility\Invoke-WebRequest','Invoke-RestMethod','Microsoft.PowerShell.Utility\Invoke-RestMethod','Get-CimInstance','CimCmdlets\Get-CimInstance','Get-WmiObject','Get-Process','Start-Process','Import-Module','Add-Type','Invoke-Expression','Invoke-ApprovalHttpOnly','Invoke-HttpOnlyLiveTransport','Read-CimOnceGitHubJson','Invoke-CimOnceCore','New-CimOnceRealAdapters','Reserve-HttpOnlyEvidenceDirectory','New-HttpOnlyDiskIO')){
        if($null -ne $ExecutionContext.InvokeCommand.GetCommand($name,[Management.Automation.CommandTypes]::All)){throw 'PURE_CAPABILITY_PRESENT'}
    }
}
$cases=[Collections.Generic.List[object]]::new()
function Check-H {param([bool]$Value);if(-not $Value){throw 'SYNTHETIC_ASSERTION'}}
function Case-H {param($Name,[scriptblock]$Body);try{$script:HFallbackType='NotObserved';Assert-HIsolation;&$Body;Assert-HIsolation;$cases.Add(@{Name=$Name;Result='PASS'})}catch{if($_.Exception.Message -cmatch '^PURE_'){throw};$cases.Add(@{Name=$Name;Result='FAIL';Type=$_.Exception.GetType().Name;FallbackFailureType=$script:HFallbackType})}}
$operator=$HSourceTexts['ApprovalHttpOnlyProcedure.ps1']
$writer=$HSourceTexts['ApprovalHttpOnlyEvidence.ps1']
Assert-HIsolation
Case-H 'exact PowerShell 7.7 runtime identity is accepted' {
    $approved=@{PowerShellVersion='7.7.0';PSEdition='Core';LanguageMode='FullLanguage';FrameworkDescription='.NET 11.0.0';UtilityAssemblySha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569';AutomationAssemblySha256='59dff4693dda77f09166bf2bf1dd982f8c6c826fa1e7379990ce985e9e8d2e4d'}
    $expected=@{utility_sha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569'}
    Check-H (Assert-HttpOnlyRuntimeIdentity -Observed $approved -Expected $expected)
}
Case-H 'old PowerShell 7.6.9 runtime identity is denied' {
    $old=@{PowerShellVersion='7.6.9';PSEdition='Core';LanguageMode='FullLanguage';FrameworkDescription='.NET 10.0.14';UtilityAssemblySha256='6cfb73421e9760d77068dc7fd462fcd4cdf75a54adebe87191792c52c0822127';AutomationAssemblySha256='e767f5c26347b254dd06fa0b65e18424cc4eb93fc3102c5a8fdd9dd88355db97'}
    $expected=@{utility_sha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569'}
    $denied=$false;try{$null=Assert-HttpOnlyRuntimeIdentity -Observed $old -Expected $expected}catch{$denied=$_.Exception.Message -ceq 'HTTP_ONLY_RUNTIME_IDENTITY'};Check-H $denied
}
Case-H 'Utility and Automation identity drift is denied' {
    $base=@{PowerShellVersion='7.7.0';PSEdition='Core';LanguageMode='FullLanguage';FrameworkDescription='.NET 11.0.0';UtilityAssemblySha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569';AutomationAssemblySha256='59dff4693dda77f09166bf2bf1dd982f8c6c826fa1e7379990ce985e9e8d2e4d'}
    $expected=@{utility_sha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569'}
    foreach($field in @('UtilityAssemblySha256','AutomationAssemblySha256')){$candidate=$base.Clone();$candidate[$field]='0'*64;$denied=$false;try{$null=Assert-HttpOnlyRuntimeIdentity -Observed $candidate -Expected $expected}catch{$denied=$_.Exception.Message -ceq 'HTTP_ONLY_RUNTIME_IDENTITY'};Check-H $denied}
}
Case-H 'Grant packet carries the exact candidate environment and Utility hash' {
    $expected=@{source_commit=('a'*40);checkout_commit=('a'*40);collector_sha256=('b'*64);safe_evidence_sha256=('c'*64);operator_sha256=('d'*64);evidence_sha256=('e'*64);source_root_sha256=('f'*64);utility_sha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569'};$packet=Get-HttpOnlyExpectedPacket $expected
    $expectedEnvironment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace'
    Check-H ($packet.environment -ceq $expectedEnvironment -and $packet.utility_sha256 -ceq $expected.utility_sha256 -and $packet.Count -eq 25 -and $operator.Contains($expectedEnvironment) -and $writer.Contains($expectedEnvironment))
}
Case-H 'Writer accepts the exact candidate environment' {
    $expectedEnvironment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace'
    $payload=@{Format='http-only-context-v1';Environment=$expectedEnvironment;OverridesAbsent=$true;PathChecks=$true}
    $bytes=ConvertTo-HttpOnlyEvidenceBytes -Name context.json -Payload $payload;Check-H ($bytes.Length -le 4096)
}
Case-H 'operator defines fixed HTTP configuration' {$p=Get-HttpOnlyTransportParameters -Address 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/999000000001';Check-H ($p.MaximumRetryCount -eq 0 -and $p.MaximumRedirection -eq 0 -and $p.ConnectionTimeoutSeconds -eq 5 -and $p.OperationTimeoutSeconds -eq 5)}
Case-H 'actual transport command binds fixed flags without sending' {
    $fake={param($parameters) Check-H ($parameters.MaximumRetryCount -eq 0 -and $parameters.MaximumRedirection -eq 0 -and $parameters.ConnectionTimeoutSeconds -eq 5 -and $parameters.OperationTimeoutSeconds -eq 5 -and $parameters.Method -ceq 'Get');return 'MEMORY_ONLY'}
    Check-H ((Invoke-HttpOnlyTransport -Address 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/999000000001' -Command $fake) -ceq 'MEMORY_ONLY')
}
Case-H 'writer has bounded fixed schemas' {$bytes=ConvertTo-HttpOnlyEvidenceBytes -Name context.json -Payload @{Format='http-only-context-v1';Environment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace';OverridesAbsent=$true;PathChecks=$true};Check-H ($bytes.Length -le 4096)}
Case-H 'writer rejects secret extra fields' {Check-H ($null -ne (Get-Command ConvertTo-HttpOnlyEvidenceBytes -ErrorAction SilentlyContinue));$blocked=$false;try{$null=ConvertTo-HttpOnlyEvidenceBytes -Name context.json -Payload @{Token='SECRET'}}catch{$blocked=$true};Check-H $blocked}
Case-H 'default admission performs no adapter work' {$r=Invoke-HttpOnlyCore;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 0 -and -not $r.AttemptConsumed)}
Case-H 'operator direct entry is closed' {Check-H ($operator.Contains("if(`$MyInvocation.InvocationName -ne '.')") -and $operator.Contains("throw 'HTTP_ONLY_DEFINITIONS_REQUIRE_OWNER_PROCEDURE'"))}
Case-H 'fixed evidence directory reserve is exclusive by source contract' {$text=$writer;Check-H ($text.Contains('CreateDirectoryW') -and $text.Contains('[IO.FileMode]::CreateNew') -and $text.Contains('.Flush($true)'))}
Case-H 'operator and writer AST parse and exclude product execution' {
    foreach($path in @($operator,$writer)){$tokens=$null;$errors=$null;$ast=[Management.Automation.Language.Parser]::ParseInput($path,[ref]$tokens,[ref]$errors);Check-H ($errors.Count -eq 0);$bad=@($ast.FindAll({param($n)$n -is [Management.Automation.Language.CommandAst] -and $n.GetCommandName() -in @('Invoke-CimOnceCore','New-CimOnceRealAdapters','Get-CimInstance','CimCmdlets\Get-CimInstance','Get-WmiObject','Get-Process','Start-Process','Build-RigarusSidecar.ps1')},$true));Check-H ($bad.Count -eq 0)}
}
    function New-HFixture {
        $expected=@{source_commit=('a'*40);checkout_commit=('a'*40);collector_sha256=('b'*64);safe_evidence_sha256=('c'*64);operator_sha256=('d'*64);evidence_sha256=('e'*64);source_root_sha256=('f'*64);utility_sha256=('1'*64)}
        $packet=Get-HttpOnlyExpectedPacket -Expected $expected
        $packet.not_before='2026-12-10T10:00:00Z';$packet.expires_at='2026-12-10T12:00:00Z'
        $body="<!-- RIGARUS-APPROVAL-HTTP-ONLY -->`n"+(ConvertTo-Json $packet -Compress)+"`n<!-- END-RIGARUS-APPROVAL-HTTP-ONLY -->"
        $comment=@{id='999000000001';user=@{login='Winfred01'};author_association='OWNER';issue_url=(Get-CimOncePolicy).IssueUrl;body=$body;created_at='2026-12-10T10:00:00Z';updated_at='2026-12-10T10:00:00Z'}
        $data=[pscustomobject]@{Calls=0;Writes=[Collections.Generic.List[string]]::new();Events=[Collections.Generic.List[object]]::new();Consumed=$false;Cleanup=0;FailCall=0;FailWrite='';CleanupFail=$false;Elapsed=[long]0;FullPages=0;ChangeBody=$false;Invalid=$false}
        $io=@{
            Preflight={param($e) if($data.Invalid){throw 'SYNTHETIC_PREFLIGHT'};return @{Format='http-only-context-v1';Environment=$packet.environment;OverridesAbsent=$true;PathChecks=$true}}.GetNewClosure()
            Reserve={if($data.Consumed){throw 'SYNTHETIC_DUPLICATE'};$data.Consumed=$true;return $true}.GetNewClosure()
            Write={param($name,$value) if($data.Writes.Contains($name)){throw 'SYNTHETIC_COLLISION'};$data.Writes.Add($name);if($data.FailWrite -ceq $name){throw [IO.IOException]::new('SECRET')};$data.Events.Add(@{Name=$name;Value=$value});return $true}.GetNewClosure()
            Get={param($address,$stage,$phase,$page)
                $data.Calls++
                if($data.FailCall -eq $data.Calls){throw [Net.Http.HttpRequestException]::new('Bearer SECRET C:\Private\secret',$null,[Net.HttpStatusCode]::Forbidden)}
                if($stage -ceq 'OwnerCommentGet'){$copy=$comment.Clone();if($data.ChangeBody -and $phase -ceq 'Revalidate'){$copy.body+=' '};return $copy}
                if($page -le $data.FullPages){return @(1..100|ForEach-Object {@{id=$_}})}
                return @(@{id='999000000001'})
            }.GetNewClosure()
            Now={return [DateTimeOffset]'2026-12-10T11:00:00Z'}
            Elapsed={return $data.Elapsed}.GetNewClosure()
            Cleanup={$data.Cleanup++;return (-not $data.CleanupFail)}.GetNewClosure()
            Finish={param($state) if($data.FailWrite -ceq 'hashes.json'){throw [IO.IOException]::new('SECRET')};return $true}.GetNewClosure()
        }
        return @{Expected=$expected;Packet=$packet;Comment=$comment;Data=$data;IO=$io}
    }
    function Run-H {param($f);Invoke-HttpOnlyCore -Admit -ExternalOwnerReview -ApprovalId '999000000001' -Expected $f.Expected -Adapters $f.IO}
    Case-H 'two short phases perform four GETs with per-GET records and terminal cleanup' {$f=New-HFixture;$r=Run-H $f;Check-H ($r.Status -ceq 'Completed' -and $r.RequestCount -eq 4 -and $f.Data.Calls -eq 4 -and $f.Data.Cleanup -eq 1 -and $r.FinalSaved);Check-H (@($f.Data.Events|Where-Object Name -like 'get-*').Count -eq 4)}
    Case-H 'four full pages and a short fifth bind maximum12 GETs' {$f=New-HFixture;$f.Data.FullPages=4;$r=Run-H $f;Check-H ($r.Status -ceq 'Completed' -and $r.RequestCount -eq 12)}
    Case-H 'full fifth page stops after six without starting Revalidate' {$f=New-HFixture;$f.Data.FullPages=5;$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 6 -and $r.PhaseCounts.Revalidate -eq 0)}
    foreach($call in @(1,2,3,4)){Case-H "failure at call$call stops, retains safe stage and cleans once" {$f=New-HFixture;$f.Data.FailCall=$call;$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq $call -and $f.Data.Calls -eq $call -and $f.Data.Cleanup -eq 1 -and $r.Diagnostic.HttpStatusCode -eq 403);Check-H ((ConvertTo-Json $r -Depth 8 -Compress) -notmatch 'SECRET|Private|Bearer')}}
    foreach($fileName in @('eligibility.json','context.json','get-01.json','result.json','hashes.json')){Case-H "partial evidence failure $fileName cannot report complete" {$f=New-HFixture;$f.Data.FailWrite=$fileName;$r=Run-H $f;Check-H ($r.Status -cne 'Completed' -and -not $r.FinalSaved);if($fileName -in @('eligibility.json','context.json')){Check-H ($r.RequestCount -eq 0)}}}
    Case-H 'cleanup uncertainty never reports complete' {$f=New-HFixture;$f.Data.CleanupFail=$true;$r=Run-H $f;Check-H ($r.Status -ceq 'Incomplete' -and $r.CleanupComplete -ceq 'Unreadable')}
    Case-H 'existing consumed attempt never sends or overwrites' {$f=New-HFixture;$f.Data.Consumed=$true;$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 0 -and $f.Data.Writes.Count -eq 0)}
    Case-H '90-second soft budget prevents any later request' {$f=New-HFixture;$f.Data.Elapsed=90000;$r=Run-H $f;Check-H ($r.RequestCount -eq 0 -and $r.Status -cne 'Completed')}
    Case-H 'changed grant at Revalidate stops on its owner GET' {$f=New-HFixture;$f.Data.ChangeBody=$true;$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 3)}
    Case-H 'failed local preflight does not consume or request' {$f=New-HFixture;$f.Data.Invalid=$true;$r=Run-H $f;Check-H (-not $r.AttemptConsumed -and $r.RequestCount -eq 0)}
    foreach($field in @('source_commit','collector_sha256','safe_evidence_sha256','operator_sha256','evidence_sha256','source_root_sha256','utility_sha256')){Case-H "owner binding $field drift denies" {$f=New-HFixture;$f.Expected[$field]='0'*$f.Expected[$field].Length;$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 1)}}
    Case-H 'old CIM Grant cannot admit HTTP-only' {$f=New-HFixture;$f.Comment.body='<!-- RIGARUS-CIM-ONEQUERY-APPROVAL -->{}<!-- END-RIGARUS-CIM-ONEQUERY-APPROVAL -->';$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 1)}
    Case-H 'no external review admits no adapter' {$f=New-HFixture;$r=Invoke-HttpOnlyCore -Admit -ApprovalId '999000000001' -Expected $f.Expected -Adapters $f.IO;Check-H ($r.RequestCount -eq 0 -and -not $r.AttemptConsumed)}
    Case-H 'post-call budget overrun remains incomplete even if parsed' {$f=New-HFixture;$data=$f.Data;$get=$f.IO.Get;$f.IO.Get={param($a,$s,$p,$i) $v=&$get $a $s $p $i;$data.Elapsed=[long]90001;return $v}.GetNewClosure();$r=Run-H $f;Check-H ($r.Status -ceq 'Incomplete' -and $r.RequestCount -eq 1)}
    Case-H 'failed GET preserves measured elapsed rather than invented zero' {$f=New-HFixture;$data=$f.Data;$f.IO.Get={param($a,$s,$p,$i) $data.Elapsed=[long]75;throw [Net.Http.HttpRequestException]::new('SECRET')}.GetNewClosure();$r=Run-H $f;Check-H ($r.Diagnostic.ElapsedMilliseconds -eq 75);$event=@($f.Data.Events|Where-Object Name -ceq 'get-01.json')[0].Value;Check-H ($event.ElapsedMilliseconds -eq 75)}
    Case-H 'partial reservation creation consumes attempt even if setup fails' {$f=New-HFixture;$data=$f.Data;$f.IO.Reserve={param($slot) $data.Consumed=$true;$slot.Created=$true;throw [IO.IOException]::new('SECRET')}.GetNewClosure();$r=Run-H $f;Check-H ($r.AttemptConsumed -and $r.RequestCount -eq 0 -and $r.Status -cne 'Completed')}
    Case-H 'actual transport uses module-qualified cmdlet' {$text=$operator;Check-H ($text.Contains('Microsoft.PowerShell.Utility\Invoke-WebRequest @Parameters'))}
    Case-H 'unknown transport parameter is rejected before fake command admission' {$blocked=$false;$called=[pscustomobject]@{Count=0};$fake={param($p)$called.Count++;return $null}.GetNewClosure();try{$null=Invoke-HttpOnlyTransport -Address 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/999000000001' -Command $fake -UnapprovedParameter 1}catch{$blocked=$_.Exception -is [Management.Automation.ParameterBindingException]};Check-H ($blocked -and $called.Count -eq 0)}
    Case-H 'transport scope refuses another endpoint without invoking command' {$called=[pscustomobject]@{Count=0};$fake={param($p)$called.Count++}.GetNewClosure();$blocked=$false;try{$null=Invoke-HttpOnlyTransport -Address 'https://example.invalid/secret' -Command $fake}catch{$blocked=$true};Check-H ($blocked -and $called.Count -eq 0)}
    Case-H 'HTTP primary and failed per-GET save remain separate' {$f=New-HFixture;$f.Data.FailCall=1;$f.Data.FailWrite='get-01.json';$r=Run-H $f;Check-H ($r.Status -ceq 'Incomplete' -and $r.PrimaryExceptionType -ceq 'HttpRequestException' -and $r.SecondaryTypes.Count -ge 1 -and -not $r.FinalSaved)}
    function New-HMemoryStore {
        $files=[Collections.Generic.Dictionary[string,byte[]]]::new([StringComparer]::Ordinal)
        $io=@{WriteNew={param($name,[byte[]]$bytes)if($files.ContainsKey($name)){throw 'MEMORY_CREATE_NEW_COLLISION'};$files.Add($name,[byte[]]$bytes.Clone());return $true}.GetNewClosure();Read={param($name)return ,$files[$name]}.GetNewClosure()}
        return @{Store=(New-HttpOnlyEvidenceStore $io);Files=$files}
    }
    Case-H 'actual evidence writer integrates with core using only memory CreateNew/readback' {$f=New-HFixture;$m=New-HMemoryStore;$store=$m.Store;$f.IO.Write={param($n,$p)Write-HttpOnlyEvidence -Store $store -Name $n -Payload $p}.GetNewClosure();$f.IO.Finish={param($s)Complete-HttpOnlyEvidence $store}.GetNewClosure();$r=Run-H $f;Check-H ($r.Status -ceq 'Completed' -and $r.FinalSaved -and $m.Files.Count -eq 8);$manifest=[Text.Encoding]::UTF8.GetString($m.Files['hashes.json'])|ConvertFrom-Json -AsHashtable;Check-H ($manifest.Files.Count -eq 7);foreach($entry in $manifest.Files.GetEnumerator()){Check-H ($entry.Value -ceq [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($m.Files[$entry.Key])).ToLowerInvariant())}}
    Case-H 'duplicate evidence file is never overwritten or retried' {$m=New-HMemoryStore;$p=@{Format='http-only-context-v1';Environment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace';OverridesAbsent=$true;PathChecks=$true};$null=Write-HttpOnlyEvidence $m.Store context.json $p;$original=[byte[]]$m.Files['context.json'].Clone();$blocked=$false;try{$null=Write-HttpOnlyEvidence $m.Store context.json $p}catch{$blocked=$true};Check-H ($blocked -and $m.Store.Failed -and [Linq.Enumerable]::SequenceEqual[byte]($original,$m.Files['context.json']))}
    Case-H 'readback mismatch refuses successful evidence receipt' {$m=New-HMemoryStore;$m.Store.IO.Read={param($n)return ,[byte[]]@(0)};$p=@{Format='http-only-context-v1';Environment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace';OverridesAbsent=$true;PathChecks=$true};$blocked=$false;try{$null=Write-HttpOnlyEvidence $m.Store context.json $p}catch{$blocked=$true};Check-H ($blocked -and $m.Store.Failed -and $m.Store.Hashes.Count -eq 0)}
    Case-H 'missing terminal files cannot produce manifest' {$m=New-HMemoryStore;$blocked=$false;try{$null=Complete-HttpOnlyEvidence $m.Store}catch{$blocked=$true};Check-H ($blocked -and -not $m.Files.ContainsKey('hashes.json'))}
    Case-H 'writer normalizes malformed sensitive diagnostic to constant safe fallback' {$p=@{Sequence=1;HttpRequestStage='OwnerCommentGet';ApprovalPhase='Initial';Page='NotObserved';Outcome='Failed';HttpStatusCode='NotObserved';Diagnostic=[pscustomobject]@{Token='SECRET'};ElapsedMilliseconds=[long]1};$b=ConvertTo-HttpOnlyEvidenceBytes get-01.json $p;$j=[Text.Encoding]::UTF8.GetString($b);Check-H ($j -notmatch 'SECRET|Token' -and ($j|ConvertFrom-Json).Diagnostic.EvidenceStatus -ceq 'Unreadable')}
    Case-H 'strict HTTP-only packet refuses duplicates, unknown fields and expired window' {
        foreach($variant in @('duplicate','extra','expired')){$f=New-HFixture;$body=$f.Comment.body;switch($variant){duplicate {$body=$body.Replace('"format":','"format":"DUPLICATE","format":')}extra {$body=$body.Replace('"format":','"Token":"SECRET","format":')}expired {$body=$body.Replace('2026-12-10T12:00:00Z','2026-12-10T10:01:00Z')}};$f.Comment.body=$body;$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq 1)}
    }
    Case-H 'safe fallback survives exact per-request evidence projection' {$fallback=New-CimOnceHttpDiagnosticFallback;$p=@{Sequence=1;HttpRequestStage='OwnerCommentGet';ApprovalPhase='Initial';Page='NotObserved';Outcome='Failed';HttpStatusCode='NotObserved';Diagnostic=$fallback;ElapsedMilliseconds=[long]1};$b=ConvertTo-HttpOnlyEvidenceBytes get-01.json $p;$record=[Text.Encoding]::UTF8.GetString($b)|ConvertFrom-Json;Check-H ((ConvertTo-Json $record.Diagnostic -Compress) -ceq (ConvertTo-Json $fallback -Compress))}
Case-H 'HTTP and provider capabilities remain absent after failures and cleanup' {Assert-HIsolation}
Case-H 'missing Fake is denied before default transport selection' {
    $reason='';try{$null=Invoke-HttpOnlyTransport -Address 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/999000000001'}catch{$reason=$_.Exception.Message;$script:HFallbackType=$_.Exception.GetType().Name}
    Check-H ($reason -ceq 'HTTP_ONLY_FAKE_REQUIRED')
}
Case-H 'explicit null Fake is denied before default transport selection' {
    $reason='';try{$null=Invoke-HttpOnlyTransport -Address 'https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/comments/999000000001' -Command $null}catch{$reason=$_.Exception.Message;$script:HFallbackType=$_.Exception.GetType().Name}
    Check-H ($reason -ceq 'HTTP_ONLY_FAKE_REQUIRED')
}
Case-H 'all missing adapter contracts deny without a GET' {
    foreach($key in @('Preflight','Reserve','Write','Get','Now','Elapsed','Cleanup','Finish')){$f=New-HFixture;$f.IO.Remove($key);$r=Run-H $f;Check-H ($r.Status -ceq 'Blocked' -and $f.Data.Calls -eq 0 -and -not $r.AttemptConsumed)}
}
Case-H 'historical simple-function binding is reproduced with a memory-only canary' {
    function Invoke-HLegacyCanary {param([string]$Address)return @{Selected='MEMORY_DEFAULT';UnusedCount=$args.Count}}
    $fake={throw 'FAKE_SHOULD_NOT_BE_BOUND'}
    $result=Invoke-HLegacyCanary -Address 'SYNTHETIC' -Command $fake
    Check-H ($result.Selected -ceq 'MEMORY_DEFAULT' -and $result.UnusedCount -eq 2)
}
Case-H 'HTTP status matrix preserves both stages and phases with no retry' {
    foreach($code in @(401,403,404,429,500,502,503,504)){
        foreach($call in @(1,2,3,4)){
            $f=New-HFixture;$data=$f.Data;$get=$f.IO.Get
            $f.IO.Get={param($a,$s,$p,$i)if($data.Calls+1 -eq $call){$data.Calls++;throw [Net.Http.HttpRequestException]::new('Bearer SECRET C:\Private\secret',$null,[Net.HttpStatusCode]$code)};return &$get $a $s $p $i}.GetNewClosure()
            $r=Run-H $f
            Check-H ($r.Status -ceq 'Blocked' -and $r.RequestCount -eq $call -and $data.Calls -eq $call -and $r.Diagnostic.HttpStatusCode -eq $code -and $r.Diagnostic.ApprovalPhase -ceq $(if($call -le 2){'Initial'}else{'Revalidate'}) -and $r.Diagnostic.HttpRequestStage -ceq $(if($call%2){'OwnerCommentGet'}else{'IssueCommentsPageGet'}))
        }
    }
}
Case-H 'synthetic DNS TCP TLS types do not infer real network causes' {
    foreach($kind in @('DNS','TCP','TLS')){
        $inner=switch($kind){DNS {[Net.Sockets.SocketException]::new([int][Net.Sockets.SocketError]::HostNotFound)} TCP {[Net.Sockets.SocketException]::new([int][Net.Sockets.SocketError]::ConnectionRefused)} TLS {[Security.Authentication.AuthenticationException]::new('SECRET')}}
        $e=[Net.Http.HttpRequestException]::new('SECRET',$inner)
        $d=New-CimOnceHttpDiagnostic -Failure $e -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -ElapsedMilliseconds 12
        Check-H ($d.InnerExceptionType -ceq $inner.GetType().Name -and $d.HttpStatusCode -ceq 'NotObserved')
    }
}
Case-H 'timeout and task cancellation remain distinct synthetic types' {
    foreach($e in @([TimeoutException]::new('SECRET'),[Threading.Tasks.TaskCanceledException]::new('SECRET'))){$d=New-CimOnceHttpDiagnostic -Failure $e -HttpRequestStage IssueCommentsPageGet -ApprovalPhase Revalidate -Page 2 -ElapsedMilliseconds 5000;Check-H ($d.ExceptionType -ceq $e.GetType().Name -and $d.HttpStatusCode -ceq 'NotObserved')}
}
Case-H 'unreadable InnerException is not a successful normal value' {
    $e=[pscustomobject]@{};$e|Add-Member -MemberType ScriptProperty -Name InnerException -Value {throw 'SECRET'}
    $d=New-CimOnceHttpDiagnostic -Failure $e -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -ElapsedMilliseconds 1
    Check-H ($d.InnerExceptionType -ceq 'Unreadable' -and $d.InnerHResult -ceq 'Unreadable' -and $d.EvidenceStatus -ceq 'Unreadable')
}
Case-H '2048 and 2049 UTF8 bytes use exact valid candidate boundaries' {
    $valid=New-CimOnceHttpDiagnostic -Failure ([Net.Http.HttpRequestException]::new('SECRET',$null,[Net.HttpStatusCode]::Forbidden)) -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -ElapsedMilliseconds 1
    foreach($size in @(2048,2049)){$seen=[pscustomobject]@{Count=0};$serializer={param($v)$seen.Count++;return ('x'*$size)}.GetNewClosure();$d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $valid -Serializer $serializer;Check-H ($seen.Count -eq 1 -and $d.EvidenceStatus -ceq $(if($size -eq 2048){'Observed'}else{'Unreadable'}))}
}
Case-H 'serialization failure retains the exact constant safe fallback' {
    $valid=New-CimOnceHttpDiagnostic -Failure ([Net.Http.HttpRequestException]::new('SECRET')) -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -ElapsedMilliseconds 1
    $d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $valid -Serializer {param($v)throw 'SECRET'}
    Check-H ((ConvertTo-Json $d -Compress) -ceq (ConvertTo-Json (New-CimOnceHttpDiagnosticFallback) -Compress))
}
Case-H 'incomplete JSON projection and illegal enums cannot fabricate evidence' {
    foreach($candidate in @((ConvertFrom-Json '{}'),(ConvertFrom-Json '{"Token":"SECRET"}'))){$d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $candidate;Check-H ($d.EvidenceStatus -ceq 'Unreadable')}
    $d=New-CimOnceHttpDiagnostic -Failure ([Net.Http.HttpRequestException]::new('SECRET')) -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -ElapsedMilliseconds 1
    $d.HttpRequestError='NotAnEnum';$d=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $d;Check-H ($d.EvidenceStatus -ceq 'Unreadable' -and $d.HttpRequestError -ceq 'NotObserved')
}
Case-H 'original sensitive exception message never reaches returned evidence' {
    $e=[Net.Http.HttpRequestException]::new('Authorization: Bearer SECRET https://private.invalid C:\Private\secret RESPONSE_BODY')
    $d=New-CimOnceHttpDiagnostic -Failure $e -HttpRequestStage OwnerCommentGet -ApprovalPhase Initial -ElapsedMilliseconds 1
    Check-H ((ConvertTo-Json $d -Compress) -notmatch 'Authorization|Bearer|SECRET|private|RESPONSE_BODY' -and $e.Message.Contains('SECRET'))
}
$fail=@($cases|Where-Object Result -eq FAIL)
return @{Suite='ApprovalHTTP-Only-Readiness-Isolated';Tests=$cases.Count;PASS=$cases.Count-$fail.Count;FAIL=$fail.Count;SKIP=0;Cases=$cases.ToArray();Isolation='EmptyInitialSessionState-ReviewedPureProjection';LiveDefinitionsLoaded=$false;RealHTTPAcceptance='NOT RUN';PhysicalRequests='NotObserved'}
}
if($MyInvocation.InvocationName -ne '.') {
    . (Join-Path $PSScriptRoot 'HttpOnlyPureTestHarness.ps1')
    $result=Invoke-HttpOnlyPureTests -SourceDirectory $PSScriptRoot
    $result | ConvertTo-Json -Depth 8
    if($result.FAIL){exit 1}
}
