
$ErrorActionPreference = "Stop"

$ProjectDir = "D:\AtmoSync-Git\AtmoSync-MicroClimate-Analytics-"
$LogDir = Join-Path $ProjectDir "logs"
$CaptureDurationSeconds = 60

New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
Set-Location $ProjectDir

$RunId = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "pipeline_$RunId.log"

$Processes = @()

Start-Transcript -Path $LogFile

try {
    $Python = (Get-Command python -ErrorAction Stop).Source

    Write-Host "Starting AtmoSync Pipeline..." -ForegroundColor Cyan

    # STEP 1: Start Kafka broker
    Write-Host "`nSTEP 1: Starting Kafka broker..." -ForegroundColor Yellow

    $DockerStatus = docker inspect -f "{{.State.Running}}" atmosync-kafka

    if ($LASTEXITCODE -ne 0) {
        throw "Kafka container atmosync-kafka was not found."
    }

    if ($DockerStatus -ne "true") {
        docker start atmosync-kafka

        if ($LASTEXITCODE -ne 0) {
            throw "Failed to start Kafka broker."
        }
    }

    # STEP 2: Start IoT simulator
    Write-Host "`nSTEP 2: Starting IoT simulator..." -ForegroundColor Yellow

    $Simulator = Start-Process -FilePath $Python `
        -ArgumentList @("-u", "main.py") `
        -WorkingDirectory $ProjectDir `
        -RedirectStandardOutput (Join-Path $LogDir "simulator_$RunId.log") `
        -RedirectStandardError (Join-Path $LogDir "simulator_error_$RunId.log") `
        -PassThru

    $Processes += $Simulator

    Start-Sleep -Seconds 3

    if ($Simulator.HasExited) {
        throw "IoT simulator failed to start."
    }

    # STEP 3: Start Kafka producer
    Write-Host "`nSTEP 3: Starting Kafka producer..." -ForegroundColor Yellow

    $Producer = Start-Process -FilePath $Python `
        -ArgumentList @("-u", "kafka/producer.py") `
        -WorkingDirectory $ProjectDir `
        -RedirectStandardOutput (Join-Path $LogDir "producer_$RunId.log") `
        -RedirectStandardError (Join-Path $LogDir "producer_error_$RunId.log") `
        -PassThru

    $Processes += $Producer

    Start-Sleep -Seconds 3

    if ($Producer.HasExited) {
        throw "Kafka producer failed to start."
    }

    # STEP 4: Start Snowflake consumer
    Write-Host "`nSTEP 4: Starting Snowflake consumer..." -ForegroundColor Yellow

    $Consumer = Start-Process -FilePath $Python `
        -ArgumentList @("-u", "kafka/consumer.py") `
        -WorkingDirectory $ProjectDir `
        -RedirectStandardOutput (Join-Path $LogDir "consumer_$RunId.log") `
        -RedirectStandardError (Join-Path $LogDir "consumer_error_$RunId.log") `
        -PassThru

    $Processes += $Consumer

    Start-Sleep -Seconds 5

    if ($Consumer.HasExited) {
        throw "Snowflake consumer failed to start. Check consumer_error_$RunId.log."
    }

    Write-Host "`nCollecting and streaming sensor data..." -ForegroundColor Cyan

    Start-Sleep -Seconds $CaptureDurationSeconds

    # STEP 5: Stop streaming processes
    Write-Host "`nSTEP 5: Stopping streaming processes..." -ForegroundColor Yellow

    foreach ($Process in $Processes) {
        if (-not $Process.HasExited) {
            Stop-Process -Id $Process.Id -Force
        }
    }

    $Processes = @()

    # STEP 6: Validate sensor data
    Write-Host "`nSTEP 6: Validating sensor data..." -ForegroundColor Yellow

    & $Python "scripts/validate_sensor_data.py"

    if ($LASTEXITCODE -ne 0) {
        throw "Sensor data validation failed."
    }

    # STEP 7: Run dbt build
    Write-Host "`nSTEP 7: Running dbt build..." -ForegroundColor Yellow

    dbt build

    if ($LASTEXITCODE -ne 0) {
        throw "dbt build failed."
    }

    Write-Host "`nAtmoSync Pipeline Completed Successfully." -ForegroundColor Green
}
catch {
    Write-Host "`nPIPELINE FAILED: $_" -ForegroundColor Red
    throw
}
finally {
    foreach ($Process in $Processes) {
        if (-not $Process.HasExited) {
            Stop-Process -Id $Process.Id -Force
        }
    }

    Stop-Transcript
}
