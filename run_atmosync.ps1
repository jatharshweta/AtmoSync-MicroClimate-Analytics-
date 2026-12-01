$ErrorActionPreference = "Stop"

$ProjectDir = "D:\AtmoSync-Git\AtmoSync-MicroClimate-Analytics-"
$LogDir = Join-Path $ProjectDir "logs"

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null

$LogFile = Join-Path $LogDir (
    "pipeline_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log"
)

Set-Location $ProjectDir

Start-Transcript -Path $LogFile

try {
    Write-Host "Starting AtmoSync Automated Pipeline..."

    dbt build

    if ($LASTEXITCODE -ne 0) {
        throw "dbt build failed"
    }

    Write-Host "AtmoSync Pipeline Completed Successfully."
}
catch {
    Write-Host "PIPELINE FAILED: $_" -ForegroundColor Red
    exit 1
}
finally {
    Stop-Transcript
}
