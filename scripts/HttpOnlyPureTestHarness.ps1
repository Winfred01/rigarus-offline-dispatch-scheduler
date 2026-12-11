# Test controller only: do not import live artifacts into the test runspace.
function Invoke-HttpOnlyPureTests {
    [CmdletBinding()]
    param([string]$SourceDirectory,[Collections.IDictionary]$SourceTexts)
    $ErrorActionPreference='Stop'
    $texts=@{};$definitions=[Collections.Generic.List[string]]::new()
    $projection=[ordered]@{
        'Collect-CimEvidenceOnce.ps1'=@('Get-CimOncePolicy','ConvertFrom-CimOnceUtc','Get-CimOnceHttpSafeProperty','New-CimOnceHttpDiagnosticFallback','ConvertTo-CimOnceBoundedHttpDiagnostic','New-CimOnceHttpDiagnostic','Get-CimOnceLiveApproval')
        'ApprovalHttpOnlyProcedure.ps1'=@('Get-HttpOnlyTransportParameters','Invoke-HttpOnlyTransport','Get-HttpOnlyExpectedPacket','Assert-HttpOnlyGrant','Invoke-HttpOnlyCore')
        'ApprovalHttpOnlyEvidence.ps1'=@('ConvertTo-HttpOnlyEvidenceBytes','New-HttpOnlyEvidenceStore','Write-HttpOnlyEvidence','Complete-HttpOnlyEvidence')
        'Test-ApprovalHttpOnlyReadiness.ps1'=@('Invoke-HttpOnlyReadinessCases')
    }
    foreach($file in $projection.Keys){
        $text=if($null -ne $SourceTexts){$SourceTexts[$file]}else{[IO.File]::ReadAllText((Join-Path $SourceDirectory $file),[Text.UTF8Encoding]::new($false,$true))}
        if($text -isnot [string] -or $text.Length -gt 131072){throw 'PURE_SOURCE_REFUSED'}
        $texts[$file]=$text;$tokens=$null;$errors=$null
        $ast=[Management.Automation.Language.Parser]::ParseInput($text,[ref]$tokens,[ref]$errors)
        if($errors.Count){throw 'PURE_PARSE_REFUSED'}
        foreach($name in $projection[$file]){
            $found=@($ast.FindAll({param($n)$n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -ceq $name},$true))
            if($found.Count -ne 1){throw 'PURE_PROJECTION_REFUSED'}
            $definitions.Add($found[0].Extent.Text)
        }
    }
    # Source-only inspections in the suite receive strings, never file handles.
    $safeCmdlets=@('ConvertTo-Json','ConvertFrom-Json','Add-Member','Set-StrictMode','Get-Command','Where-Object','ForEach-Object')
    $allowed=@($safeCmdlets)+@($projection.Values|ForEach-Object {$_})+@('Check-H','Case-H','New-HFixture','Run-H','New-HMemoryStore','Assert-HIsolation','Invoke-HLegacyCanary')
    $combined=$definitions -join "`n"
    $tokens=$null;$errors=$null;$audit=[Management.Automation.Language.Parser]::ParseInput($combined,[ref]$tokens,[ref]$errors)
    foreach($node in $audit.FindAll({param($n)$n -is [Management.Automation.Language.CommandAst]},$true)){
        $name=$node.GetCommandName()
        if($node.InvocationOperator -eq [Management.Automation.Language.TokenKind]::Dot){throw 'PURE_DOT_SOURCE_REFUSED'}
        if($null -eq $name -and $node.CommandElements[0].Extent.Text -cnotin @('$Command','$Body','$get','$a.Get','$a.Now','$a.Elapsed','$a.Write','$Adapters.Preflight','$Adapters.Reserve','$Adapters.Write','$Adapters.Now','$Adapters.Cleanup','$Adapters.Finish','$Store.IO.WriteNew','$Store.IO.Read','$Fetch','$Serializer')){throw 'PURE_DYNAMIC_COMMAND_REFUSED'}
        if($null -ne $name -and $name -cnotin $allowed){
            # Missing real commands in old default parameter blocks are inspected
            # but never admitted. Safe RED exercises that old fallback only after
            # independent command absence checks; no live definition is loaded.
            $scope=$node.Parent
            while($null -ne $scope -and $scope -isnot [Management.Automation.Language.FunctionDefinitionAst]){$scope=$scope.Parent}
            $legacyFallback=$null -ne $scope -and (($name -ceq 'Read-CimOnceGitHubJson' -and $scope.Name -ceq 'Get-CimOnceLiveApproval') -or ($name -ceq 'Microsoft.PowerShell.Utility\Invoke-WebRequest' -and $scope.Name -ceq 'Invoke-HttpOnlyTransport' -and $node.Extent.StartOffset -lt $scope.Body.EndBlock.Extent.StartOffset))
            if(-not $legacyFallback){throw "PURE_COMMAND_REFUSED:$name"}
        }
    }
    $types=@('string','bool','int','long','byte','byte[]','object','type','enum','math','convert','ref','switch','scriptblock','pscustomobject','ordered','StringComparer','StringComparison','DateTimeOffset','IDisposable','CmdletBinding','ValidateSet','Collections.IDictionary','Collections.Generic.List[object]','Collections.Generic.List[string]','Collections.Generic.Dictionary[string,object]','Collections.Generic.Dictionary[string,byte[]]','Text.Encoding','Text.UTF8Encoding','Text.Json.JsonDocument','Text.Json.JsonValueKind','Security.Cryptography.SHA256','Linq.Enumerable','IO.IOException','Net.Http.HttpRequestException','Net.Http.HttpRequestError','Net.HttpStatusCode','Management.Automation.Language.Parser','Management.Automation.Language.CommandAst','Management.Automation.ParameterBindingException','Management.Automation.CommandNotFoundException')
    $types+=@('Management.Automation.CommandTypes','Globalization.CultureInfo','Globalization.DateTimeStyles','Net.Sockets.SocketException','Net.Sockets.SocketError','Security.Authentication.AuthenticationException','TimeoutException','Threading.Tasks.TaskCanceledException')
    foreach($node in $audit.FindAll({param($n)$n -is [Management.Automation.Language.TypeExpressionAst] -or $n -is [Management.Automation.Language.TypeConstraintAst]},$true)){
        if($node.TypeName.FullName -notin $types){throw ('PURE_TYPE_REFUSED:'+ $node.TypeName.FullName)}
    }
    foreach($node in $audit.FindAll({param($n)$n -is [Management.Automation.Language.InvokeMemberExpressionAst]},$true)){
        if($node.Member -isnot [Management.Automation.Language.StringConstantExpressionAst]){throw 'PURE_DYNAMIC_MEMBER_REFUSED'}
        if($node.Member.Extent.Text -match '^(Invoke|InvokeScript|InvokeMember|Load|LoadFrom|Create|Start|Send|SendAsync|GetResponse|Download.*)$'){throw 'PURE_MEMBER_REFUSED'}
    }
    foreach($node in $audit.FindAll({param($n)$n -is [Management.Automation.Language.AssignmentStatementAst]},$true)){
        if($node.Left.Extent.Text -match '^\$(global:|env:|PSModuleAutoLoadingPreference|ExecutionContext|HSourceTexts)'){throw 'PURE_ISOLATION_WRITE_REFUSED'}
    }
    # Empty state, not CreateDefault. No providers, aliases, applications or live
    # functions are registered here. Module autoload is disabled before opening.
    $iss=[Management.Automation.Runspaces.InitialSessionState]::Create()
    $iss.Variables.Add([Management.Automation.Runspaces.SessionStateVariableEntry]::new('PSModuleAutoLoadingPreference','None','Test isolation'))
    $iss.Variables.Add([Management.Automation.Runspaces.SessionStateVariableEntry]::new('HSourceTexts',$texts,'Source data only'))
    foreach($name in $safeCmdlets){
        $cmd=Get-Command $name -CommandType Cmdlet -ErrorAction Stop
        $iss.Commands.Add([Management.Automation.Runspaces.SessionStateCmdletEntry]::new($name,$cmd.ImplementingType,$null))
    }
    foreach($function in $audit.EndBlock.Statements){
        if($function -isnot [Management.Automation.Language.FunctionDefinitionAst]){throw 'PURE_TOP_LEVEL_REFUSED'}
        $body=$function.Body.Extent.Text
        $iss.Commands.Add([Management.Automation.Runspaces.SessionStateFunctionEntry]::new($function.Name,$body.Substring(1,$body.Length-2)))
    }
    $runspace=[Management.Automation.Runspaces.RunspaceFactory]::CreateRunspace($iss)
    $ps=$null
    try{
        $runspace.Open()
        $context=$runspace.SessionStateProxy.GetVariable('ExecutionContext')
        $context.SessionState.Applications.Clear()
        $context.SessionState.Scripts.Clear()
        $ps=[Management.Automation.PowerShell]::Create();$ps.Runspace=$runspace
        $null=$ps.AddCommand('Invoke-HttpOnlyReadinessCases');$results=$ps.Invoke()
        if($ps.HadErrors){throw 'PURE_RUNSPACE_FAILURE'}
        return $results
    }finally{if($null -ne $ps){$ps.Dispose()};$runspace.Dispose()}
}
