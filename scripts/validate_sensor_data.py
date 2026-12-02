import csv
import math
from pathlib import Path

file_path = Path(__file__).resolve().parent.parent / "sensor_readings.csv"

required_columns = [
    "timestamp",
    "container_id",
    "temperature_c",
    "humidity_percent",
    "vibration_mm_s",
    "sensor_status"
]

if not file_path.exists():
    print("ERROR: sensor_readings.csv not found")
    raise SystemExit(1)

with open(file_path, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    if not reader.fieldnames or not all(
        column in reader.fieldnames for column in required_columns
    ):
        print("ERROR: Required columns are missing")
        raise SystemExit(1)

    rows = list(reader)

    if not rows:
        print("ERROR: Sensor CSV contains no data records")
        raise SystemExit(1)

missing_count = 0
invalid_count = 0
duplicate_count = 0
range_error_count = 0
seen_records = set()

sensor_invalid_counts = {
    "temperature_c": 0,
    "humidity_percent": 0,
    "vibration_mm_s": 0
}

for row in rows:

    if any(not (row.get(col) or "").strip() for col in required_columns):
        missing_count += 1

    key = (row.get("timestamp"), row.get("container_id"))

    if key in seen_records:
        duplicate_count += 1

    seen_records.add(key)

    values = {}

    for column in sensor_invalid_counts:
        try:
            value = float(row.get(column, ""))
            if not math.isfinite(value):
                raise ValueError("Non-finite value")
            values[column] = value
        except (ValueError, TypeError):
            invalid_count += 1
            sensor_invalid_counts[column] += 1

    if len(values) == 3:
        temperature = values["temperature_c"]
        humidity = values["humidity_percent"]
        vibration = values["vibration_mm_s"]

        if not (-50 <= temperature <= 100):
            range_error_count += 1

        if not (0 <= humidity <= 100):
            range_error_count += 1

        if vibration < 0:
            range_error_count += 1

print("\n--- AtmoSync Sensor Data Validation ---")
print("Total Records:", len(rows))
print("Records with Missing Values:", missing_count)
print("Invalid Numeric Values:", invalid_count)
print("Duplicate Records:", duplicate_count)
print("Sensor Range Errors:", range_error_count)

print("\n--- Sensor-wise Invalid Values ---")

for sensor, count in sensor_invalid_counts.items():
    print(f"{sensor}: {count}")

if (missing_count == 0 and invalid_count == 0
        and duplicate_count == 0 and range_error_count == 0):
    print("\nData Quality Status: PASSED")
else:
    print("\nData Quality Status: ISSUES FOUND")

# Save validation report
report_path = file_path.parent / "logs" / "sensor_validation_report.txt"

report_lines = [
    "AtmoSync Sensor Data Validation Report",
    "--------------------------------------",
    f"Total Records: {len(rows)}",
    f"Missing Records: {missing_count}",
    f"Invalid Numeric Values: {invalid_count}",
    f"Duplicate Records: {duplicate_count}",
    f"Sensor Range Errors: {range_error_count}",
    "",
    "Sensor-wise Invalid Values:"
]

for sensor, count in sensor_invalid_counts.items():
    report_lines.append(f"{sensor}: {count}")

report_lines.append(
    "Data Quality Status: " +
    ("PASSED" if missing_count == 0 and invalid_count == 0
     and duplicate_count == 0 and range_error_count == 0
     else "ISSUES FOUND")
)

report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text("\n".join(report_lines), encoding="utf-8")

print("\nValidation report saved to:", report_path)


# Return a failure exit code when data quality checks fail
if (missing_count > 0 or invalid_count > 0
        or duplicate_count > 0 or range_error_count > 0):
    raise SystemExit(1)
