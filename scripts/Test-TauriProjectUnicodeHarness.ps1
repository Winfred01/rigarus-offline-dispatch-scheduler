$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'TauriProjectUnicode.ps1')
Initialize-ProjectUnicodeInput
$text = 'SYN-14-UI'
$packets = [RigarusProjectUnicode]::Packets($text)
if ([Runtime.InteropServices.Marshal]::SizeOf([type][RigarusProjectUnicode+Input]) -ne 40 -or $packets.Length -ne 18) {
    throw 'Windows x64 Unicode input ABI/length mismatch.'
}
for ($i = 0; $i -lt $text.Length; $i++) {
    $down = $packets[$i * 2]; $up = $packets[$i * 2 + 1]
    if ($down.type -ne 1 -or $up.type -ne 1 -or $down.data.keyboard.vk -ne 0 -or $up.data.keyboard.vk -ne 0 -or
        $down.data.keyboard.scan -ne [int]$text[$i] -or $up.data.keyboard.scan -ne [int]$text[$i] -or
        $down.data.keyboard.flags -ne 4 -or $up.data.keyboard.flags -ne 6) { throw 'Literal Project text was mapped to layout-dependent virtual keys.' }
}
Write-Host 'PASS: Project exact literal Unicode packets and x64 ABI'
$rejected = $false
try { [RigarusProjectUnicode]::Packets('Other synthetic text') | Out-Null } catch { $rejected = $true }
if (-not $rejected) { throw 'Unreviewed text accepted.' }
Write-Host 'PASS: Project unreviewed text rejected'
$rejected = $false
try { [RigarusProjectUnicode]::Send([IntPtr]::Zero,123,$text) } catch { $rejected = $_.Exception.ToString().Contains('exact owned foreground') }
if (-not $rejected) { throw 'Unowned input was allowed.' }
Write-Host 'PASS: Project unowned input rejected before OS injection'
foreach ($count in @(0,17)) {
    $rejected = $false
    try { [RigarusProjectUnicode]::RequireComplete($count,18,5) } catch { $rejected = $_.Exception.ToString().Contains('never resend') }
    if (-not $rejected) { throw 'Unknown/partial delivery accepted.' }
}
[RigarusProjectUnicode]::RequireComplete(18,18,0)
Write-Host 'PASS: Project unknown/partial delivery fails closed; full count accepted'
