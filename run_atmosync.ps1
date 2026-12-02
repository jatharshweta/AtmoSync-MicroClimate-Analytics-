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
    Write-Host "Starting AtmoSync Automated Pipeline..." -ForegroundColor Cyan

    Write-Host "`nSTEP 1: Validating sensor data..." -ForegroundColor Yellow
    python scripts\validate_sensor_data.py

    if ($LASTEXITCODE -ne 0) {
        throw "Sensor data validation failed. dbt build was skipped."
    }

    Write-Host "`nSTEP 2: Running dbt build..." -ForegroundColor Yellow
    dbt build

    if ($LASTEXITCODE -ne 0) {
        throw "dbt build failed."
    }

    Write-Host "`nAtmoSync Pipeline Completed Successfully." -ForegroundColor Green
}
catch {
    Write-Host "PIPELINE FAILED: $_" -ForegroundColor Red
    exit 1
}
finally {
    Stop-Transcript
}
