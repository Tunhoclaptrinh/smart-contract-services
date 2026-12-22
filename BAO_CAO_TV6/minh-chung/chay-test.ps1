param([string]$Workspace = (Join-Path $PSScriptRoot '../..'))

$ErrorActionPreference = 'Stop'
$output = New-Item -ItemType Directory -Force -Path (Join-Path $PSScriptRoot 'lan-chay')
$Workspace = (Resolve-Path -LiteralPath $Workspace).Path

function Invoke-Checks($Repo, $Name, $PnpmArgs) {
    Push-Location (Join-Path $Workspace $Repo)
    try {
        $log = Join-Path $output.FullName "$Name.log"
        $ErrorActionPreference = 'Continue'
        & pnpm.cmd @PnpmArgs 2>&1 | Tee-Object -FilePath $log
        if ($LASTEXITCODE -ne 0) { throw "Kiểm thử $Name thất bại. Xem $log" }
    } finally {
        Pop-Location
    }
}

Invoke-Checks 'btl-backend-audit' 'audit' @('test')
$common = @('exec', 'vitest', 'run', '--pool=threads', '--maxWorkers=2', '--testTimeout=60000')
$coverage = @('--coverage', '--coverage.include=src/features/audit/**/*.tsx', '--coverage.exclude=**/*.test.tsx')
Invoke-Checks 'btl-frontend' 'web-audit-guide-coverage' ($common + @('src/features/audit','src/features/guide/GuidePage.test.tsx') + $coverage + "--coverage.reportsDirectory=$($output.FullName)/coverage")
Invoke-Checks 'btl-frontend' 'web-header-notifications' ($common + 'src/shared/layout/useNotifications.test.tsx')
