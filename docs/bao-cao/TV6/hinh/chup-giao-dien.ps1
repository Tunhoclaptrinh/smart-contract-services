param(
    [string]$Workspace = (Join-Path $PSScriptRoot '../..'),
    [string]$WebUrl = 'http://127.0.0.1:5173'
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path -LiteralPath (Join-Path $Workspace 'btl-frontend')).Path
$kit = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
$output = New-Item -ItemType Directory -Force -Path (Join-Path $kit 'minh-chung/anh-chup-lai')
$names = @('tv6-audit-workspace', 'tv6-integrity', 'tv6-audit-dlq', 'tv6-audit-csv', 'tv6-audit-csv-denied', 'tv6-access', 'tv6-doi-chieu-ma-bam')
$failures = @()
Push-Location $repo
try {
    foreach ($name in $names) {
        $dest = New-Item -ItemType Directory -Force -Path (Join-Path $output.FullName $name)
        $inputFile = Join-Path $kit "minh-chung/kich-ban/$name.scenario.json"
        $scenario = Get-Content -Raw -Encoding UTF8 -LiteralPath $inputFile | ConvertFrom-Json
        $scenario.viewports = @('1440x900', '390x844')
        $scenarioFile = Join-Path $dest.FullName "$name.scenario.json"
        $json = ConvertTo-Json -InputObject $scenario -Depth 30
        [IO.File]::WriteAllText($scenarioFile, $json, [Text.UTF8Encoding]::new($false))
        node scripts/screenshots.mjs --scenario $scenarioFile --url $WebUrl --out $dest.FullName
        if ($LASTEXITCODE -ne 0) { $failures += $name }
    }
} finally {
    Pop-Location
}
if ($failures.Count) { throw "Kịch bản cần xem lại trong thư mục anh-chup-lai gồm $($failures -join ', ')" }
