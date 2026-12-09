$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
# Extract definitions only: never execute the disk driver's top-level entry.
$tokens = $null; $parseErrors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile((Join-Path $PSScriptRoot 'Test-SafeEvidenceDisk.ps1'), [ref]$tokens, [ref]$parseErrors)
if ($parseErrors.Count) { throw 'DISK_DRIVER_PARSE' }
foreach ($definition in $ast.FindAll({ param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] }, $false)) {
    . ([scriptblock]::Create($definition.Extent.Text))
}
$passed = 0
Assert-Disk $true 'SHOULD_NOT_THROW'; $passed++
$rejected = $false
try { Assert-Disk $false 'EXPECTED_FALSE' } catch { $rejected = $_.Exception.Message -ceq 'EXPECTED_FALSE' }
if (-not $rejected) { throw 'ASSERT_FALSE_NOT_REJECTED' }; $passed++
for ($i = 0; $i -lt 3; $i++) { Assert-Disk $true 'REPEATED_TRUE' }; $passed++
$reserved = @('True', 'False', 'null', 'PID', 'Host', 'HOME', 'PSVersionTable')
$badParameters = @($ast.FindAll({ param($n) $n -is [Management.Automation.Language.ParameterAst] -and $n.Name.VariablePath.UserPath -in $reserved }, $true))
if ($badParameters.Count) { throw 'RESERVED_PARAMETER' }; $passed++
$calls = [Collections.Generic.List[string]]::new()
function Write-CimEvidenceNew { param($Directory, $Name, $Text) $calls.Add("$Directory/$Name/$Text") }
$writer = New-DiskWriter 'SYNTHETIC_ONLY'
& $writer.Write 'minimum.txt' 'Synthetic'
if ($writer.Expected.Count -ne 1 -or $writer.Failures.Count -ne 0 -or $calls.Count -ne 1) { throw 'EXACT_WRITER_BINDING' }; $passed++
# Replacing the name must not change the implementation already captured by writer.
function Write-CimEvidenceNew { throw 'REPLACEMENT_MUST_NOT_RUN' }
& $writer.Write 'context.txt' 'Synthetic'
if ($writer.Expected.Count -ne 2 -or $calls.Count -ne 2) { throw 'WRITER_BINDING_DRIFT' }; $passed++
$failedWriter = New-DiskWriter 'SYNTHETIC_ONLY'
$rejected = $false
try { & $failedWriter.Write 'minimum.txt' 'Synthetic' } catch { $rejected = $true }
if (-not $rejected -or $failedWriter.Expected.Count -ne 0 -or $failedWriter.Failures.Count -ne 1) { throw 'FAILED_WRITE_REPORTED_SAVED' }; $passed++
$native = @($ast.FindAll({ param($n) $n -is [Management.Automation.Language.CommandAst] -and $n.GetCommandName() -in @('Get-CimInstance', 'Get-Process', 'Start-Process', 'New-CimSession', 'Invoke-CimMethod') }, $true))
if ($native.Count) { throw 'LIVE_OBSERVATION_IN_DISK_DRIVER' }; $passed++
[pscustomobject]@{ Suite = 'PureDiskDriverHelpers'; PASS = $passed; FAIL = 0; RealDiskWrites = 0; RealCIM = 0; Worker = 0; SQLite = 0 } | ConvertTo-Json
