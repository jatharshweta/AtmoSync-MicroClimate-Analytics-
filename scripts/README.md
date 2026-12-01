# Sensor Data Validation

## Purpose
This script checks the quality of AtmoSync sensor readings.

## Validations
- Missing values
- Invalid numeric values
- Duplicate timestamp and container records

## Input
sensor_readings.csv

## Execution
Run from the project root:

python scripts/validate_sensor_data.py

## Output
Displays total records, missing values, invalid numeric values and duplicate records.

Note: This script is intended for data-quality checking. Final execution testing is pending.

## Error Handling
- Checks whether sensor_readings.csv exists.
- Verifies that required CSV columns are available.
- Handles invalid numeric values.
- Reports missing values and duplicate records.
- Stops execution if required columns are missing.

## Expected CSV Columns
- timestamp
- container_id
- temperature_c
- humidity_percent
- vibration_mm_s
- sensor_status
