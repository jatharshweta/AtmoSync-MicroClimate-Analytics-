
import csv
import json
import time
from pathlib import Path
from kafka import KafkaProducer

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "sensor_readings.csv"

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda value: json.dumps(value).encode("utf-8")
)

print("AtmoSync Kafka Producer Started!")

try:
    with open(CSV_FILE, "r", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)

        # Ignore old records; process only newly appended readings
        file.seek(0, 2)

        while True:
            line = file.readline()

            if not line:
                time.sleep(0.2)
                continue

            values = next(csv.reader([line]))
            reading = dict(zip(headers, values))

            reading["temperature_c"] = float(reading["temperature_c"])
            reading["humidity_percent"] = float(reading["humidity_percent"])
            reading["vibration_mm_s"] = float(reading["vibration_mm_s"])

            producer.send("sensor_readings", value=reading)
            producer.flush()

            print(
                f"Sent: {reading['container_id']} | "
                f"{reading['temperature_c']} °C"
            )

except KeyboardInterrupt:
    print("\nProducer stopped.")

finally:
    producer.close()
