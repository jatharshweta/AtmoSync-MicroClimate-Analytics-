# AtmoSync Documentation Index

This document provides quick access to the project documentation, implementation details and important source-code folders.

## Project Documentation

| File | Description |
|---|---|
| README.md | Project overview, objectives and technology stack |
| PROJECT_SUMMARY.md | Project summary and objectives |
| PROJECT_STATUS.md | Week-wise development progress |
| WEEK4_IMPLEMENTATION.md | Week 4 implementation details |
| CHANGELOG.md | Project updates and modifications |
| DOCUMENTATION_INDEX.md | Documentation directory |
| SETUP_GUIDE.md | Project setup instructions |
| project_architecture.md | System architecture and data flow |
| data_sources.md | Dataset and data source information |
| OPTIMIZATION.md | Snowflake and dbt optimization notes |
| dbt_README.md | dbt project documentation |

## Main Project Folders

| Folder | Description |
|---|---|
| kafka/ | Kafka Producer and Consumer source code |
| frontend/ | Streamlit dashboard application and assets |
| scripts/ | Sensor validation and utility scripts |
| atmosync_dbt/models/ | dbt staging and analytical SQL models |
| atmosync_dbt/seeds/ | Market price and container route datasets |
| logs/ | Sensor validation and pipeline execution reports |

## Important Source Files

| File | Description |
|---|---|
| main.py | Main sensor simulation application |
| sensor_readings.csv | Simulated sensor readings |
| kafka/producer.py | Publishes sensor readings to Kafka |
| kafka/consumer.py | Consumes Kafka messages and writes to Snowflake |
| frontend/app.py | Streamlit dashboard |
| scripts/validate_sensor_data.py | Sensor data quality validation |
| run_atmosync.ps1 | Sensor validation and dbt pipeline script |
| atmosync_dbt/dbt_project.yml | dbt project configuration |

## Main Technologies

- Python
- Apache Kafka
- Snowflake
- dbt Core
- SQL
- Streamlit
- Plotly
- Docker
- Git and GitHub

## Project Development Status

Core simulation, analytics, dashboard and validation components have been developed.

Kafka-to-Snowflake integration and final pipeline integration remain pending verification.

Complete end-to-end testing will be performed after development is finished.

## Project Repository

[AtmoSync - GitHub Repository](https://github.com/jatharshweta/AtmoSync-MicroClimate-Analytics-)
