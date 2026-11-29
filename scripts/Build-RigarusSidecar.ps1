$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$root = Split-Path -Parent $PSScriptRoot
$output = Join-Path $root 'artifacts/sidecar'
$commit = (& git -C $root rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $commit -cnotmatch '^[a-f0-9]{40}$') { throw 'Build commit unavailable.' }
$buildFolder = Join-Path $output 'build'
New-Item -ItemType Directory -Force -Path $buildFolder | Out-Null
$buildInfo = Join-Path $buildFolder 'rigarus-build.json'
[IO.File]::WriteAllText($buildInfo, (@{ application_version = '0.1.0'; build_commit = $commit } | ConvertTo-Json -Compress), [Text.UTF8Encoding]::new($false))
Push-Location (Join-Path $root 'src/Rigarus.Backend')
try {
    uv run --locked --group bundle pyinstaller --noconfirm --onedir --console `
        --name Rigarus.Sidecar `
        --hidden-import uvicorn.lifespan.on `
        --add-data "$buildInfo;." `
        --distpath $output `
        --workpath (Join-Path $output 'build') `
        --specpath (Join-Path $output 'build') `
        rigarus_backend/sidecar.py
}
finally {
    Pop-Location
}
