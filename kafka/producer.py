import csv
import json
import time
from pathlib import Path
from datetime import datetime
from kafka import KafkaProducer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "sensor_readings.csv"

REQUIRED_FIELDS = [
    "timestamp",
    "container_id",
    "temperature_c",
    "humidity_percent",
    "vibration_mm_s",
    "sensor_status",
]

producer = None

try:
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"CSV file not found: {CSV_FILE}")

    producer = KafkaProducer(
        bootstrap_servers="localhost:9092",
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
        acks="all",
        retries=5,
    )

    print("AtmoSync Kafka Producer Started!")
    print("Monitoring new sensor readings...\n")

    with open(CSV_FILE, "r", newline="", encoding="utf-8-sig") as file:
        csv_reader = csv.reader(file)

        headers = next(csv_reader, None)

        if not headers:
            raise ValueError("Sensor CSV is empty.")

        headers = [header.strip() for header in headers]

        missing = [
            field for field in REQUIRED_FIELDS
            if field not in headers
        ]

        if missing:
            raise ValueError(
                "Missing CSV columns: " + ", ".join(missing)
            )

        # Skip existing records and monitor only new appended rows.
        file.seek(0, 2)

        while True:
            line = file.readline()

            if not line:
                time.sleep(0.2)
                continue

            try:
                values = next(csv.reader([line]))

                if len(values) != len(headers):
                    raise ValueError("CSV row has an incorrect number of columns.")

                reading = dict(zip(headers, values))

                reading = {
                    key: value.strip()
                    for key, value in reading.items()
                }

                missing_values = [
                    field for field in REQUIRED_FIELDS
                    if not reading.get(field)
                ]

                if missing_values:
                    raise ValueError(
                        "Missing values: " + ", ".join(missing_values)
                    )

                datetime.fromisoformat(reading["timestamp"])

                for field in [
                    "temperature_c",
                    "humidity_percent",
                    "vibration_mm_s",
                ]:
                    reading[field] = float(reading[field])

                # Send to Kafka and confirm broker acknowledgement.
                future = producer.send(
                    "sensor_readings",
                    value=reading
                )

                future.get(timeout=10)

                print(
                    f"Sent to Kafka: {reading['container_id']} | "
                    f"{reading['temperature_c']} C"
                )

            except Exception as exc:
                print(f"Invalid reading skipped: {exc}")

except KeyboardInterrupt:
    print("\nProducer stopped by user.")

finally:
    if producer is not None:
        producer.flush()
        producer.close()

    print("Kafka Producer connection closed.")
