$ErrorActionPreference='Stop'
. (Join-Path $PSScriptRoot 'TauriFixtureKeys.ps1')
Initialize-FixtureKeys
foreach($key in @(0x24,0x28,0x0d)) {
    $a=[RigarusFixtureKeys]::Pack([uint16]$key)
    $flags=if($key -eq 0x0d){0}else{1}
    if($a.Count -ne 2 -or $a[0].type -ne 1 -or $a[0].data.key.vk -ne $key -or
        $a[1].data.key.vk -ne $key -or $a[0].data.key.flags -ne $flags -or $a[1].data.key.flags -ne ($flags -bor 2)) {throw 'Incorrect one-pair input.'}
    Write-Host 'PASS: exact fixture virtual-key packet'
}
$rejected=$false
try{[RigarusFixtureKeys]::Pack(65)|Out-Null}catch{$rejected=$true}
if(-not $rejected){throw 'Arbitrary fixture key accepted.'}
$rejected=$false
try{[RigarusFixtureKeys]::Send([IntPtr]::Zero,0,0x24)}catch{$rejected=$true}
if(-not $rejected){throw 'Unowned input accepted.'}
Write-Host 'PASS: unsupported key and unowned input rejected without injection'
$rejected=$false
try{[RigarusFixtureKeys]::ParkPointer([IntPtr]::Zero,0)}catch{$rejected=$true}
if(-not $rejected){throw 'Unowned pointer movement accepted.'}
[RigarusFixtureKeys]::RestorePointer()
Write-Host 'PASS: unowned pointer guard rejects before movement; empty restoration is inert'
