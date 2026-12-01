# AtmoSync - Setup Guide

## Prerequisites
- Python 3.10 or later
- Apache Kafka
- Snowflake Account
- dbt-snowflake
- Git

## Python Setup
Run: pip install -r requirements.txt

## Kafka Configuration
- Bootstrap server: localhost:9092
- Topic: sensor_readings

## Snowflake Configuration
Configure credentials in .streamlit/secrets.toml
Database: ATMOSYNC_DB
Schema: RAW

## dbt Commands
- dbt compile
- dbt build

## Security
Never upload passwords, tokens, or secrets to GitHub.
