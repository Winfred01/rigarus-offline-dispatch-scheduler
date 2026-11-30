$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'TauriOwnedInputTrace.ps1')
Initialize-OwnedInputTrace
foreach ($case in @(@{ Hwnd = [IntPtr]::Zero; Pid = 123 }, @{ Hwnd = [IntPtr](-1); Pid = 123 })) {
    $rejected = $false
    try { $trace = [RigarusOwnedInputTrace]::new($case.Hwnd, $case.Pid); $trace.Dispose() }
    catch { $rejected = $_.Exception.ToString().Contains('Owned input HWND/PID mismatch') }
    if (-not $rejected) { throw 'Unowned window was accepted by input observer.' }
    Write-Host 'PASS: input observer rejects unowned HWND before installing hook'
}
