
import json
import yaml
from pathlib import Path
from datetime import datetime

from kafka import KafkaConsumer, TopicPartition, OffsetAndMetadata
import snowflake.connector


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DBT_PROFILE_PATH = Path.home() / ".dbt" / "profiles.yml"

consumer = None
conn = None
cursor = None

try:
    # Load Snowflake configuration from dbt profile
    if not DBT_PROFILE_PATH.exists():
        raise FileNotFoundError(
            f"dbt profile not found: {DBT_PROFILE_PATH}"
        )

    with open(DBT_PROFILE_PATH, "r", encoding="utf-8") as file:
        profiles = yaml.safe_load(file)

    profile = profiles["atmosync_dbt"]
    target = profile.get("target", "dev")
    sf = profile["outputs"][target]

    required_settings = ["account", "user", "warehouse"]
    missing = [
        key for key in required_settings
        if not sf.get(key)
    ]

    if missing:
        raise ValueError(
            "Missing Snowflake settings: " + ", ".join(missing)
        )

    # Snowflake local OAuth authentication
    params = {
        "account": sf["account"],
        "user": sf["user"],
        "warehouse": sf["warehouse"],
        "database": "ATMOSYNC_DB",
        "schema": "RAW",
        "authenticator": "OAUTH_AUTHORIZATION_CODE",
    }

    if sf.get("role"):
        params["role"] = sf["role"]

    print("Connecting to Snowflake using local OAuth...")
    conn = snowflake.connector.connect(**params)
    cursor = conn.cursor()

    print("Snowflake connection successful!")

    # Kafka consumer
    consumer = KafkaConsumer(
        "sensor_readings",
        bootstrap_servers="localhost:9092",
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        group_id="atmosync-snowflake-consumer",
        value_deserializer=lambda x: json.loads(
            x.decode("utf-8")
        ),
    )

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
        "TIMESTAMP", CONTAINER_ID, TEMPERATURE_C,
        HUMIDITY_PERCENT, VIBRATION_MM_S, SENSOR_STATUS
    )
    VALUES (
        source.reading_time, source.container_id,
        source.temperature_c, source.humidity_percent,
        source.vibration_mm_s, source.sensor_status
    )
    """

    print("AtmoSync Kafka-Snowflake Consumer Started!")
    print("Waiting for sensor readings...")

    for message in consumer:
        try:
            reading = message.value

            required = [
                "timestamp",
                "container_id",
                "temperature_c",
                "humidity_percent",
                "vibration_mm_s",
                "sensor_status",
            ]

            missing = [
                key for key in required
                if key not in reading or reading[key] is None
            ]

            if missing:
                raise ValueError(
                    "Missing fields: " + ", ".join(missing)
                )

            timestamp = datetime.fromisoformat(
                reading["timestamp"]
            )

            values = (
                timestamp,
                str(reading["container_id"]),
                float(reading["temperature_c"]),
                float(reading["humidity_percent"]),
                float(reading["vibration_mm_s"]),
                str(reading["sensor_status"]),
            )

            cursor.execute(insert_sql, values)
            conn.commit()

            # Commit Kafka offset only after Snowflake succeeds
            partition = TopicPartition(
                message.topic,
                message.partition
            )

            offsets = {
                partition: OffsetAndMetadata(
                    message.offset + 1, ""
                )
            }

            consumer.commit(offsets=offsets)

            print(
                f"Saved to Snowflake: {values[1]} | "
                f"{values[2]} C | {values[5]}"
            )

        except Exception as exc:
            conn.rollback()
            print(
                f"Failed to process message "
                f"at offset {message.offset}: {exc}"
            )
            raise

except KeyboardInterrupt:
    print("Consumer stopped by user.")

except Exception as exc:
    print(f"Kafka-Snowflake pipeline failed: {exc}")
    raise

finally:
    if consumer is not None:
        consumer.close()

    if cursor is not None:
        cursor.close()

    if conn is not None:
        conn.close()

    print("Kafka and Snowflake connections closed.")
