
import json
import tomllib
from pathlib import Path
from datetime import datetime

from kafka import KafkaConsumer
import snowflake.connector


# -----------------------------------------
# 1. PROJECT CONFIGURATION
# -----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SECRETS_PATH = PROJECT_ROOT / ".streamlit" / "secrets.toml"

with open(SECRETS_PATH, "rb") as f:
    sf = tomllib.load(f)["snowflake"]


# -----------------------------------------
# 2. SNOWFLAKE OAUTH CONNECTION
# -----------------------------------------

params = {
    "account": sf["account"],
    "user": sf["user"],
    "warehouse": sf["warehouse"],
    "database": "ATMOSYNC_DB",
    "schema": "RAW",
    "authenticator": "OAUTH_AUTHORIZATION_CODE"
}

if sf.get("role"):
    params["role"] = sf["role"]


print("Connecting to Snowflake...")

conn = snowflake.connector.connect(**params)
cursor = conn.cursor()

print("Snowflake OAuth connection successful!")


# -----------------------------------------
# 3. KAFKA CONSUMER CONFIGURATION
# -----------------------------------------

consumer = KafkaConsumer(
    "sensor_readings",
    bootstrap_servers="localhost:9092",
    auto_offset_reset="earliest",
    enable_auto_commit=False,
    group_id="atmosync-snowflake-consumer",
    value_deserializer=lambda x: json.loads(x.decode("utf-8"))
)


# -----------------------------------------
# 4. SNOWFLAKE MERGE QUERY
# -----------------------------------------

insert_sql = """
MERGE INTO ATMOSYNC_DB.RAW.SENSOR_READINGS AS target
USING (
    SELECT
        %s::TIMESTAMP_NTZ AS reading_time,
        %s AS container_id,
        %s AS temperature_c,
        %s AS humidity_percent,
        %s AS vibration_mm_s,
        %s AS sensor_status
) AS source

ON target."TIMESTAMP" = source.reading_time
AND target.CONTAINER_ID = source.container_id

WHEN NOT MATCHED THEN
INSERT (
    "TIMESTAMP",
    CONTAINER_ID,
    TEMPERATURE_C,
    HUMIDITY_PERCENT,
    VIBRATION_MM_S,
    SENSOR_STATUS
)
VALUES (
    source.reading_time,
    source.container_id,
    source.temperature_c,
    source.humidity_percent,
    source.vibration_mm_s,
    source.sensor_status
)
"""


# -----------------------------------------
# 5. START CONSUMING KAFKA MESSAGES
# -----------------------------------------

print("\nAtmoSync Kafka-Snowflake Consumer Started!")
print("Waiting for sensor readings...\n")

try:
    for message in consumer:

        reading = message.value

        try:
            timestamp = datetime.fromisoformat(
                reading["timestamp"]
            )

            cursor.execute(
                insert_sql,
                (
                    timestamp,
                    reading["container_id"],
                    float(reading["temperature_c"]),
                    float(reading["humidity_percent"]),
                    float(reading["vibration_mm_s"]),
                    reading["sensor_status"]
                )
            )

            conn.commit()

            # Commit Kafka offset only after Snowflake succeeds
            consumer.commit()

            print(
                f"Saved to Snowflake: "
                f"{reading['container_id']} | "
                f"{reading['temperature_c']} °C | "
                f"{reading['sensor_status']}"
            )

        except Exception as exc:
            conn.rollback()

            print("Failed to save reading:", exc)
            raise


except KeyboardInterrupt:
    print("\nConsumer stopped by user.")

finally:
    consumer.close()
    cursor.close()
    conn.close()

    print("Kafka and Snowflake connections closed.")
