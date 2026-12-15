# Definitions-only operator artifact. No HTTP, context or filesystem action on import.
function Get-HttpOnlyTransportParameters {
    param([string]$Address)
    if($Address -cnotmatch '^https://api\.github\.com/repos/Winfred01/rigarus-offline-dispatch-scheduler/issues/(comments/[1-9][0-9]{9,19}|169/comments\?per_page=100&page=[1-5])$'){throw 'HTTP_ONLY_ENDPOINT'}
    return @{Uri=$Address;Method='Get';Headers=@{Accept='application/vnd.github+json';'User-Agent'='Rigarus-CimOneQuery'};MaximumRetryCount=0;MaximumRedirection=0;ConnectionTimeoutSeconds=5;OperationTimeoutSeconds=5;ErrorAction='Stop'}
}
function Invoke-HttpOnlyTransport {
    [CmdletBinding()]
    param([string]$Address,[scriptblock]$Command)
    if($null -eq $Command){throw 'HTTP_ONLY_FAKE_REQUIRED'}
    $parameters=Get-HttpOnlyTransportParameters -Address $Address
    # No WebSession, credential, proxy, TLS override, retry loop or redirect path.
    return &$Command $parameters
}
function Invoke-HttpOnlyLiveTransport {
    [CmdletBinding()]
    param([string]$Address)
    # This explicit live adapter is excluded from the pure-test projection.
    # Only the separately Owner-approved operator selects it.
    return Invoke-HttpOnlyTransport -Address $Address -Command {param($Parameters) Microsoft.PowerShell.Utility\Invoke-WebRequest @Parameters}
}
function Assert-HttpOnlyRuntimeIdentity {
    param($Observed,$Expected)
    $approved=[ordered]@{
        PowerShellVersion='7.7.0'
        PSEdition='Core'
        LanguageMode='FullLanguage'
        FrameworkDescription='.NET 11.0.0'
        UtilityAssemblySha256='3bafe535f394213a451abbc37499d80fdf0530c762cae50147eafe114f9ef569'
        AutomationAssemblySha256='59dff4693dda77f09166bf2bf1dd982f8c6c826fa1e7379990ce985e9e8d2e4d'
    }
    if($null -eq $Observed -or $Observed.Count -ne $approved.Count){throw 'HTTP_ONLY_RUNTIME_IDENTITY'}
    foreach($key in $approved.Keys){if(-not $Observed.Contains($key) -or $Observed[$key] -cne $approved[$key]){throw 'HTTP_ONLY_RUNTIME_IDENTITY'}}
    if($null -eq $Expected -or $Expected.utility_sha256 -cne $approved.UtilityAssemblySha256){throw 'HTTP_ONLY_RUNTIME_IDENTITY'}
    return $true
}
function Get-HttpOnlyExpectedPacket {
    param([Collections.IDictionary]$Expected)
    $p=[ordered]@{format='rigarus-approval-http-only-owner-v1';decision='APPROVED';plan='AM1-APPROVAL-HTTP-ONLY-v1'}
    foreach($key in @('source_commit','checkout_commit','collector_sha256','safe_evidence_sha256','operator_sha256','evidence_sha256','source_root_sha256','utility_sha256')){$p[$key]=$Expected[$key]}
    $p.environment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace'
    $p.not_before='OWNER_MUST_SET';$p.expires_at='OWNER_MUST_SET';$p.output_directory='.local/approval-http-only-v1'
    $p.initial_max_gets=6;$p.revalidate_max_gets=6;$p.total_max_gets=12;$p.max_pages=5;$p.per_page=100
    $p.request_timeout_sec=5;$p.soft_budget_sec=90;$p.automatic_redirects=$false;$p.automatic_retries=$false
    $p.result_policy='BoundedDiagnosticsOnly-NoCIM'
    return $p
}
function Assert-HttpOnlyGrant {
    param($Envelope,[string]$Id,[Collections.IDictionary]$Expected,[DateTimeOffset]$Now,[switch]$OwnerOnly)
    if($Id -cnotmatch '^[1-9][0-9]{9,19}$' -or $Id -in @('7576457508','7574243635','7533974554','7530720655','7506863376','7500593368','7478868548')){throw 'NEW_HTTP_ONLY_GRANT_REQUIRED'}
    if($Envelope.Id -cne $Id -or $Envelope.Author -cne 'Winfred01' -or $Envelope.Association -cne 'OWNER' -or $Envelope.IssueUrl -cne (Get-CimOncePolicy).IssueUrl -or $Envelope.CreatedUtc -cne $Envelope.UpdatedUtc){throw 'HTTP_OWNER_IDENTITY'}
    if(-not $OwnerOnly -and $Envelope.LatestId -cne $Id){throw 'HTTP_OWNER_NOT_LATEST'}
    $body=$Envelope.Body
    if($body -isnot [string] -or [Text.Encoding]::UTF8.GetByteCount($body) -gt 16384 -or $body -cnotmatch '(?s)\A\s*<!-- RIGARUS-APPROVAL-HTTP-ONLY -->\s*(\{.*\})\s*<!-- END-RIGARUS-APPROVAL-HTTP-ONLY -->\s*\z'){throw 'HTTP_OWNER_PACKET'}
    $json=$Matches[1];$want=Get-HttpOnlyExpectedPacket $Expected
    $doc=[Text.Json.JsonDocument]::Parse($json)
    try{
        if($doc.RootElement.ValueKind -ne [Text.Json.JsonValueKind]::Object){throw 'HTTP_OWNER_OBJECT'}
        $actual=[Collections.Generic.Dictionary[string,object]]::new([StringComparer]::Ordinal)
        foreach($property in $doc.RootElement.EnumerateObject()){
            $name=$property.Name
            if(-not $want.Contains($name) -or $actual.ContainsKey($name)){throw 'HTTP_OWNER_FIELDS'}
            if($want[$name] -is [bool]){if($property.Value.ValueKind -notin @([Text.Json.JsonValueKind]::True,[Text.Json.JsonValueKind]::False)){throw 'HTTP_OWNER_TYPE'};$v=$property.Value.GetBoolean()}
            elseif($want[$name] -is [int]){$v=0;if($property.Value.ValueKind -ne [Text.Json.JsonValueKind]::Number -or -not $property.Value.TryGetInt32([ref]$v)){throw 'HTTP_OWNER_TYPE'}}
            else{if($property.Value.ValueKind -ne [Text.Json.JsonValueKind]::String){throw 'HTTP_OWNER_TYPE'};$v=$property.Value.GetString()}
            $actual.Add($name,$v)
        }
        if($actual.Count -ne $want.Count){throw 'HTTP_OWNER_FIELDS'}
        foreach($key in $want.Keys){if($key -cnotin @('not_before','expires_at') -and $actual[$key] -cne $want[$key]){throw 'HTTP_OWNER_BINDING'}}
        $start=ConvertFrom-CimOnceUtc $actual['not_before'];$end=ConvertFrom-CimOnceUtc $actual['expires_at'];$created=ConvertFrom-CimOnceUtc $Envelope.CreatedUtc
        if($start -gt $Now -or $Now -ge $end -or $end -le $start -or ($end-$start).TotalHours -gt 24 -or $created -lt $start -or $created -gt $Now -or $created -ge $end){throw 'HTTP_OWNER_WINDOW'}
    }finally{$doc.Dispose()}
    return $true
}
function Invoke-HttpOnlyCore {
    param([switch]$Admit,[switch]$ExternalOwnerReview,[string]$ApprovalId,[Collections.IDictionary]$Expected,[Collections.IDictionary]$Adapters)
    $state=[ordered]@{Format='http-only-result-v1';Status='Blocked';Stage='Admission';PrimaryExceptionType='NotObserved';Diagnostic='NotObserved';RequestCount=0;PhaseCounts=[ordered]@{Initial=0;Revalidate=0};AttemptConsumed=$false;CleanupComplete='NotObserved';FinalSaved=$false;SecondaryTypes=@();migration_allowed=$false;preparation_allowed=$false;verified_quiescent=$false}
    if(-not $Admit -or -not $ExternalOwnerReview -or $ApprovalId -cnotmatch '^[1-9][0-9]{9,19}$' -or $ApprovalId -in @('7576457508','7574243635','7533974554')){return [pscustomobject]$state}
    $flow=[pscustomobject]@{State=$state;Expected=$Expected;Adapters=$Adapters;Id=$ApprovalId;LastNow=$null;InitialBody=$null;CurrentPhase='Initial';Primary=$null;PersistenceFailed=$false}
    $reservation=[pscustomobject]@{Created=$false}
    try{
        foreach($key in @('Preflight','Reserve','Write','Get','Now','Elapsed','Cleanup','Finish')){if($null -eq $Adapters -or -not $Adapters.Contains($key) -or $Adapters[$key] -isnot [scriptblock]){throw 'HTTP_ONLY_ADAPTER_CONTRACT'}}
        $state.Stage='Preflight';$context=&$Adapters.Preflight $Expected
        $state.Stage='Reserve';if((&$Adapters.Reserve $reservation) -cne $true){throw 'HTTP_ONLY_RESERVATION'};$state.AttemptConsumed=$true
        $state.Stage='Evidence'
        $eligibility=@{Format='http-only-eligibility-v1';SourceCommit=$Expected.source_commit;CheckoutCommit=$Expected.checkout_commit;SourceRootHash=$Expected.source_root_sha256;CollectorHash=$Expected.collector_sha256;SafeHash=$Expected.safe_evidence_sha256;OperatorHash=$Expected.operator_sha256;EvidenceHash=$Expected.evidence_sha256;UtilityHash=$Expected.utility_sha256;OwnerApprovalId=$ApprovalId;Qualified=$true}
        try{if((&$Adapters.Write 'eligibility.json' $eligibility) -cne $true -or (&$Adapters.Write 'context.json' $context) -cne $true){throw 'HTTP_ONLY_PRECONTEXT_SAVE'}}catch{$flow.PersistenceFailed=$true;throw}
        $fetch={param($address,$stage,$phase,$page)
            $s=$flow.State;$a=$flow.Adapters
            $base='https://api.github.com/repos/Winfred01/rigarus-offline-dispatch-scheduler'
            $expectedAddress=if($stage -ceq 'OwnerCommentGet' -and $page -eq 0){"$base/issues/comments/$($flow.Id)"}elseif($stage -ceq 'IssueCommentsPageGet' -and $page -ge 1 -and $page -le 5){"$base/issues/169/comments?per_page=100&page=$page"}else{throw 'HTTP_ONLY_REQUEST_SHAPE'}
            if($address -cne $expectedAddress -or $phase -cne $flow.CurrentPhase -or $s.RequestCount -ge 12 -or $s.PhaseCounts[$phase] -ge 6){throw 'HTTP_ONLY_REQUEST_BUDGET'}
            $now=&$a.Now;$before=&$a.Elapsed
            if($now -isnot [DateTimeOffset] -or ($null -ne $flow.LastNow -and $now -lt $flow.LastNow) -or $before -isnot [long] -or $before -lt 0 -or $before -ge 90000){throw 'HTTP_ONLY_CLOCK_OR_BUDGET'}
            $flow.LastNow=$now;$s.RequestCount++;$s.PhaseCounts[$phase]++
            $event=[ordered]@{Sequence=$s.RequestCount;HttpRequestStage=$stage;ApprovalPhase=$phase;Page=$(if($page){$page}else{'NotObserved'});Outcome='Failed';HttpStatusCode='NotObserved';Diagnostic='NotObserved';ElapsedMilliseconds=[long]0}
            $value=$null;$failure=$null
            try{
                $value=&$a.Get $address $stage $phase $page
                $after=&$a.Elapsed
                if($after -isnot [long] -or $after -lt $before){throw 'HTTP_ONLY_CLOCK'}
                $event.ElapsedMilliseconds=[long]($after-$before)
                if($after -ge 90000){$event.Outcome='OverBudget';$s.Status='Incomplete';throw 'HTTP_ONLY_OVERRUN'}
                $event.Outcome='Parsed'
            }catch{
                $failure=$_;$flow.Primary=$_
                try{$after=&$a.Elapsed;if($after -isnot [long] -or $after -lt $before){throw 'HTTP_ONLY_CLOCK'};$event.ElapsedMilliseconds=[long]($after-$before);if($after -ge 90000){$s.Status='Incomplete'}}catch{$event.ElapsedMilliseconds='Unreadable';$s.Status='Incomplete'}
                $ms=if($event.ElapsedMilliseconds -is [long]){$event.ElapsedMilliseconds}else{[long]0}
                $diag=New-CimOnceHttpDiagnostic -Failure $failure -HttpRequestStage $stage -ApprovalPhase $phase -Page $page -ElapsedMilliseconds $ms
                if($event.ElapsedMilliseconds -isnot [long]){$diag.ElapsedMilliseconds='Unreadable';$diag.EvidenceStatus='Unreadable';$diag=ConvertTo-CimOnceBoundedHttpDiagnostic -Candidate $diag}
                $s.Diagnostic=$diag;$event.Diagnostic=$diag;$event.HttpStatusCode=$diag.HttpStatusCode
            }
            try{if((&$a.Write ('get-{0:D2}.json' -f $s.RequestCount) $event) -cne $true){throw 'HTTP_ONLY_GET_SAVE'}}catch{$flow.PersistenceFailed=$true;if($null -eq $failure){throw};if($s.SecondaryTypes.Count -lt 4){$s.SecondaryTypes+=@($_.Exception.GetType().Name)}}
            if($null -ne $failure){throw $failure}
            if($stage -ceq 'OwnerCommentGet'){
                $owner=[pscustomobject]@{Id=[string]$value.id;Author=$value.user.login;Association=$value.author_association;IssueUrl=$value.issue_url;Body=$value.body;CreatedUtc=$value.created_at;UpdatedUtc=$value.updated_at}
                $null=Assert-HttpOnlyGrant -Envelope $owner -Id $flow.Id -Expected $flow.Expected -Now (&$a.Now) -OwnerOnly
                if($phase -ceq 'Revalidate' -and $value.body -cne $flow.InitialBody){throw 'HTTP_ONLY_GRANT_CHANGED'}
            }
            return $value
        }.GetNewClosure()
        foreach($phase in @('Initial','Revalidate')){
            $state.Stage=$phase;$flow.CurrentPhase=$phase
            $grant=Get-CimOnceLiveApproval -Id $ApprovalId -ApprovalPhase $phase -Fetch $fetch
            $null=Assert-HttpOnlyGrant -Envelope $grant -Id $ApprovalId -Expected $Expected -Now (&$Adapters.Now)
            if($phase -ceq 'Initial'){$flow.InitialBody=$grant.Body}elseif($grant.Body -cne $flow.InitialBody){throw 'HTTP_ONLY_GRANT_CHANGED'}
        }
        $state.Status='Completed';$state.Stage='Complete'
    }catch{
        if($state.Status -cne 'Incomplete'){$state.Status=if($state.AttemptConsumed -and $state.Stage -ceq 'Evidence'){'Incomplete'}else{'Blocked'}}
        $state.PrimaryExceptionType=$_.Exception.GetType().Name
        if($flow.PersistenceFailed){$state.Status='Incomplete'}
    }finally{
        if($reservation.Created -ceq $true){$state.AttemptConsumed=$true}
        try{if($null -ne $Adapters -and $Adapters.Contains('Cleanup')){if((&$Adapters.Cleanup) -cne $true){throw 'HTTP_ONLY_CLEANUP'};$state.CleanupComplete=$true}}catch{$state.CleanupComplete='Unreadable';$state.Status='Incomplete';if($state.SecondaryTypes.Count -lt 4){$state.SecondaryTypes+=@($_.Exception.GetType().Name)}}
        if($state.AttemptConsumed){
            try{if((&$Adapters.Write 'result.json' $state) -cne $true -or $flow.PersistenceFailed -or (&$Adapters.Finish $state) -cne $true){throw 'HTTP_ONLY_TERMINAL_SAVE'};$state.FinalSaved=$true}catch{$state.Status='Incomplete';$state.FinalSaved=$false;if($state.SecondaryTypes.Count -lt 4){$state.SecondaryTypes+=@($_.Exception.GetType().Name)}}
        }
    }
    return [pscustomobject]$state
}

function Assert-HttpOnlyNormalPath {
    param([string]$Path)
    $cursor=[IO.Path]::GetFullPath($Path)
    while($cursor){
        $item=Get-Item -LiteralPath $cursor -Force -ErrorAction Stop
        if(-not $item.PSIsContainer -or ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0 -or $item.LinkType){throw 'HTTP_ONLY_PATH_TYPE'}
        $cursor=Split-Path $cursor -Parent
    }
}
function Get-HttpOnlyLocalEligibility {
    param([string]$Root,[Collections.IDictionary]$Expected,$Pins)
    $environment='Windows11-x64-build26200-PowerShell7.7.0-Core-FullLanguage-.NET11.0.0-NonAdmin-workspace'
    foreach($key in @('source_commit','checkout_commit')){if($Expected[$key] -cnotmatch '^[a-f0-9]{40}$'){throw 'HTTP_ONLY_EXPECTED_COMMIT'}}
    foreach($key in @('collector_sha256','safe_evidence_sha256','operator_sha256','evidence_sha256','source_root_sha256','utility_sha256')){if($Expected[$key] -cnotmatch '^[a-f0-9]{64}$'){throw 'HTTP_ONLY_EXPECTED_HASH'}}
    if(-not $IsWindows -or [Environment]::OSVersion.Version.Build -ne 26200 -or [Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture -ne [Runtime.InteropServices.Architecture]::X64 -or $PSVersionTable.PSVersion.ToString() -cne '7.7.0' -or $PSVersionTable.PSEdition -cne 'Core' -or $ExecutionContext.SessionState.LanguageMode.ToString() -cne 'FullLanguage' -or [Runtime.InteropServices.RuntimeInformation]::FrameworkDescription -cne '.NET 11.0.0' -or $env:CODEX_PERMISSION_PROFILE -cne ':workspace'){throw 'HTTP_ONLY_ENVIRONMENT'}
    foreach($name in @('HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','NO_PROXY','DOTNET_STARTUP_HOOKS','DOTNET_ADDITIONAL_DEPS','DOTNET_SHARED_STORE','PSModulePath_OVERRIDE','SSL_CERT_FILE','SSL_CERT_DIR','REQUESTS_CA_BUNDLE','CURL_CA_BUNDLE','GH_TOKEN','GITHUB_TOKEN','PSExecutionPolicyPreference')){if(-not [string]::IsNullOrEmpty([Environment]::GetEnvironmentVariable($name))){throw 'HTTP_ONLY_ENV_OVERRIDE'}}
    foreach($name in [Environment]::GetEnvironmentVariables().Keys){if([string]$name -match '^DOTNET_SYSTEM_NET_HTTP_'){throw 'HTTP_ONLY_ENV_OVERRIDE'}}
    if($PSDefaultParameterValues.Count -ne 0){throw 'HTTP_ONLY_PARAMETER_OVERRIDE'}
    $identity=[Security.Principal.WindowsIdentity]::GetCurrent()
    try{
        if(([Security.Principal.WindowsPrincipal]::new($identity)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'HTTP_ONLY_ADMIN'}
        Assert-HttpOnlyNormalPath $Root;Assert-HttpOnlyNormalPath (Join-Path $Root '.local');Assert-HttpOnlyNormalPath (Join-Path $Root 'scripts')
        $ownedPaths=@($Root,(Join-Path $Root '.local'),(Join-Path $Root 'scripts'))
        foreach($fileName in @('Collect-CimEvidenceOnce.ps1','SafeEvidence.ps1','ApprovalHttpOnlyProcedure.ps1','ApprovalHttpOnlyEvidence.ps1')){$ownedPaths+=@(Join-Path $Root ('scripts/'+$fileName))}
        foreach($path in $ownedPaths){
            $acl=Get-Acl -LiteralPath $path -ErrorAction Stop
            if($acl.GetOwner([Security.Principal.SecurityIdentifier]).Value -cne $identity.User.Value){throw 'HTTP_ONLY_OWNER'}
            $trusted=@($identity.User.Value,'S-1-5-18','S-1-5-32-544','S-1-3-0')
            $mask=[Security.AccessControl.FileSystemRights]::Write -bor [Security.AccessControl.FileSystemRights]::Delete -bor [Security.AccessControl.FileSystemRights]::ChangePermissions -bor [Security.AccessControl.FileSystemRights]::TakeOwnership
            foreach($rule in $acl.GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier])){if($rule.AccessControlType -eq [Security.AccessControl.AccessControlType]::Allow -and ($rule.FileSystemRights -band $mask) -ne 0 -and $rule.IdentityReference.Value -cnotin $trusted){throw 'HTTP_ONLY_UNTRUSTED_WRITE_ACL'}}
        }
    }finally{$identity.Dispose()}
    $rootText=[IO.Path]::GetFullPath($Root).TrimEnd([char[]]'\/').ToUpperInvariant()
    if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([Text.Encoding]::UTF8.GetBytes($rootText))).ToLowerInvariant() -cne $Expected.source_root_sha256){throw 'HTTP_ONLY_ROOT_IDENTITY'}
    if(Test-Path -LiteralPath (Join-Path $Root '.local/approval-http-only-v1')){throw 'HTTP_ONLY_ALREADY_ATTEMPTED'}
    $dirty=@(&git -C $Root --no-optional-locks status --porcelain=v1 --untracked-files=all 2>$null)
    if($LASTEXITCODE -ne 0 -or $dirty.Count){throw 'HTTP_ONLY_DIRTY_SOURCE'}
    $head=&git -C $Root rev-parse HEAD 2>$null
    if($LASTEXITCODE -ne 0 -or $head -cne $Expected.checkout_commit){throw 'HTTP_ONLY_CHECKOUT_IDENTITY'}
    foreach($pair in @(@('Collect-CimEvidenceOnce.ps1','collector_sha256'),@('SafeEvidence.ps1','safe_evidence_sha256'),@('ApprovalHttpOnlyProcedure.ps1','operator_sha256'),@('ApprovalHttpOnlyEvidence.ps1','evidence_sha256'))){
        $relative='scripts/'+$pair[0];$path=Join-Path $Root $relative
        if(((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0){throw 'HTTP_ONLY_SOURCE_REPARSE'}
        $file=[IO.File]::Open($path,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read)
        $Pins.Add($file)
        if($file.Length -gt 65536){throw 'HTTP_ONLY_SOURCE_SIZE'}
        $bytes=[byte[]]::new([int]$file.Length);$file.ReadExactly($bytes,0,$bytes.Length)
        if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant() -cne $Expected[$pair[1]]){throw 'HTTP_ONLY_SOURCE_HASH'}
        $blob=&git -C $Root rev-parse ($Expected.source_commit+':'+$relative) 2>$null
        if($LASTEXITCODE -ne 0){throw 'HTTP_ONLY_SOURCE_COMMIT'}
        $header=[Text.Encoding]::UTF8.GetBytes("blob $($bytes.Length)`0")
        if([Convert]::ToHexString([Security.Cryptography.SHA1]::HashData([byte[]]($header+$bytes))).ToLowerInvariant() -cne $blob){throw 'HTTP_ONLY_GIT_BLOB'}
    }
    $command=Get-Command Microsoft.PowerShell.Utility\Invoke-WebRequest -ErrorAction Stop
    if($command.CommandType -ne 'Cmdlet'){throw 'HTTP_ONLY_COMMAND_IDENTITY'}
    $automationAssembly=[System.Management.Automation.PSObject].Assembly
    $observed=[ordered]@{
        PowerShellVersion=$PSVersionTable.PSVersion.ToString()
        PSEdition=$PSVersionTable.PSEdition
        LanguageMode=$ExecutionContext.SessionState.LanguageMode.ToString()
        FrameworkDescription=[Runtime.InteropServices.RuntimeInformation]::FrameworkDescription
        UtilityAssemblySha256=(Get-FileHash -LiteralPath $command.ImplementingType.Assembly.Location -Algorithm SHA256).Hash.ToLowerInvariant()
        AutomationAssemblySha256=(Get-FileHash -LiteralPath $automationAssembly.Location -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    $null=Assert-HttpOnlyRuntimeIdentity -Observed $observed -Expected $Expected
    foreach($name in @('MaximumRetryCount','MaximumRedirection','ConnectionTimeoutSeconds','OperationTimeoutSeconds')){if(-not $command.Parameters.ContainsKey($name)){throw 'HTTP_ONLY_COMMAND_PARAMETERS'}}
    return @{Format='http-only-context-v1';Environment=$environment;OverridesAbsent=$true;PathChecks=$true}
}
function Invoke-ApprovalHttpOnly {
    param([switch]$Admit,[switch]$ExternalOwnerReview,[string]$ApprovalId,[Collections.IDictionary]$Expected)
    if(-not $Admit -or -not $ExternalOwnerReview){return Invoke-HttpOnlyCore}
    $ErrorActionPreference='Stop'
    $root=Split-Path $PSScriptRoot -Parent
    $pins=[Collections.Generic.List[IO.Stream]]::new();$clock=[Diagnostics.Stopwatch]::StartNew()
    $disk=[pscustomobject]@{Store=$null}
    $adapters=@{
        Preflight={param($expected) Get-HttpOnlyLocalEligibility -Root $root -Expected $expected -Pins $pins}.GetNewClosure()
        Reserve={param($slot)
            Assert-HttpOnlyNormalPath $root
            $path=Join-Path $root '.local/approval-http-only-v1'
            $created=Reserve-HttpOnlyEvidenceDirectory -Directory $path
            $slot.Created=$true
            $disk.Store=New-HttpOnlyEvidenceStore -IO (New-HttpOnlyDiskIO -Directory $path)
            return $created
        }.GetNewClosure()
        Write={param($name,$payload) Write-HttpOnlyEvidence -Store $disk.Store -Name $name -Payload $payload}.GetNewClosure()
        Get={param($address,$stage,$phase,$page) Read-CimOnceGitHubJson -Uri $address -HttpRequestStage $stage -ApprovalPhase $phase -Page $page -Fetch ${function:Invoke-HttpOnlyLiveTransport}}
        Now={[DateTimeOffset]::UtcNow}
        Elapsed={return [long]$clock.ElapsedMilliseconds}.GetNewClosure()
        Cleanup={$ok=$true;foreach($pin in $pins){try{$pin.Dispose()}catch{$ok=$false}};$clock.Stop();return $ok}.GetNewClosure()
        Finish={param($state) Complete-HttpOnlyEvidence -Store $disk.Store}.GetNewClosure()
    }
    return Invoke-HttpOnlyCore -Admit -ExternalOwnerReview -ApprovalId $ApprovalId -Expected $Expected -Adapters $adapters
}
if($MyInvocation.InvocationName -ne '.'){throw 'HTTP_ONLY_DEFINITIONS_REQUIRE_OWNER_PROCEDURE'}
