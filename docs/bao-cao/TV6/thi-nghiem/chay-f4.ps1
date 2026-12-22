param(
    [Parameter(Mandatory)] [string]$Project,
    [string]$Workspace = (Join-Path $PSScriptRoot '../..')
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $Workspace 'btl-backend-audit')).Path
$output = New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot 'lan-chay')
Push-Location $repo
try {
    node service/experiments/signed-f4.mjs --project $Project --baseline --out (Join-Path $output.FullName 'f4-baseline.json')
    if ($LASTEXITCODE -ne 0) { throw 'Lượt đối chứng F4 thất bại.' }
    node service/experiments/signed-f4.mjs --project $Project --out (Join-Path $output.FullName 'f4-outage.json')
    if ($LASTEXITCODE -ne 0) { throw 'Lượt gây lỗi F4 thất bại.' }
} finally {
    Pop-Location
}
