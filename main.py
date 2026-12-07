
import csv
import random
import time
from datetime import datetime

CONTAINERS = {
    "CONT_001": {
        "temperature": (10, 12),
        "humidity": (96, 99),
        "vibration": (0.9, 1.2)
    },
    "CONT_002": {
        "temperature": (4, 6),
        "humidity": (85, 92),
        "vibration": (0.2, 0.5)
    }
}

OUTPUT_FILE = "sensor_readings.csv"
INTERVAL_SECONDS = 5


def validate_reading(reading):
    if not (2 <= reading["temperature_c"] <= 8):
        return "CHECK_REQUIRED"

    if not (80 <= reading["humidity_percent"] <= 95):
        return "CHECK_REQUIRED"

    if not (0.1 <= reading["vibration_mm_s"] <= 0.8):
        return "CHECK_REQUIRED"

    return "VALID"


fieldnames = [
    "timestamp",
    "container_id",
    "temperature_c",
    "humidity_percent",
    "vibration_mm_s",
    "sensor_status"
]

print("AtmoSync Continuous IoT Simulator Started!")
print("CONT_001: HIGH RISK")
print("CONT_002: SAFE")
print("Press CTRL+C to stop.")

try:
    with open(OUTPUT_FILE, "a", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        if file.tell() == 0:
            writer.writeheader()

        while True:
            for container_id, profile in CONTAINERS.items():

                reading = {
                    "timestamp": datetime.now().isoformat(),
                    "container_id": container_id,
                    "temperature_c": round(
                        random.uniform(*profile["temperature"]), 2
                    ),
                    "humidity_percent": round(
                        random.uniform(*profile["humidity"]), 2
                    ),
                    "vibration_mm_s": round(
                        random.uniform(*profile["vibration"]), 2
                    )
                }

                reading["sensor_status"] = validate_reading(reading)

                writer.writerow(reading)
                file.flush()

                risk_label = (
                    "HIGH RISK"
                    if container_id == "CONT_001"
                    else "SAFE"
                )

                print(
                    f"{container_id} | "
                    f"{reading['temperature_c']} C | "
                    f"{reading['humidity_percent']}% | "
                    f"{reading['vibration_mm_s']} mm/s | "
                    f"{risk_label} | "
                    f"{reading['sensor_status']}"
                )

            time.sleep(INTERVAL_SECONDS)

except KeyboardInterrupt:
    print("\nSimulator stopped safely.")
