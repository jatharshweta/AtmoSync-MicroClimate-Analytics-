# AtmoSync - Project Status

## Week 1 - Sensor Simulation and Streaming

### Implemented
- Python IoT sensor simulator
- Two simulated transportation containers
- Temperature, humidity and vibration readings
- Sensor readings stored in CSV
- Kafka topic: sensor_readings
- Python Kafka Producer
- Local Kafka message publishing

### Pending
- Final Kafka-to-Snowflake integration verification

## Week 2 - Data Warehousing and ELT

### Implemented
- Snowflake database configuration
- RAW schema and sensor readings table
- dbt Core with Snowflake adapter
- dbt staging models
- Container analytics models
- Market price and route seed datasets
- Data quality test configurations
- dbt documentation and model lineage

### Pending
- Final verification of all dbt models against integrated data

## Week 3 - Analytics and Dashboard

### Implemented
- Streamlit analytics dashboard
- Overview and Analytics section
- Container Monitoring section
- Market Intelligence section
- Interactive Plotly visualizations
- Container-level analytics
- Temperature analysis
- Spoilage risk analysis
- Market recommendations

### Pending
- Final dashboard integration with the complete data pipeline

## Week 4 - Advanced Analytics and Automation

### Implemented
- Temperature risk scoring
- Humidity risk scoring
- Vibration risk scoring
- Exposure risk scoring
- Combined spoilage risk classification
- Net arbitrage margin calculation
- Estimated spoilage loss
- Container rerouting recommendations
- Sensor data validation script
- Missing-value and duplicate detection
- Numeric and sensor range validation
- Sensor validation report generation
- PowerShell pipeline script
- Timestamp-based pipeline logging
- Dashboard data quality summary
- Dashboard UI improvements

### Pending
- Complete Kafka-to-Snowflake integration
- Final dbt and Snowflake integration
- Complete pipeline integration
- Final documentation updates
- End-to-end testing

## Additional Improvements - Future Scope

- Physical IoT sensor integration
- Windows Task Scheduler configuration
- Slack and Email notifications
- Snowflake performance benchmarking
- Apache Superset deployment
- Live agricultural market-price integration

## Project Assumptions and Limitations

- Sensor readings are simulated prototype data.
- No physical IoT sensors are connected.
- Commodity prices and financial inputs use mock data.
- Risk thresholds and spoilage percentages are prototype assumptions.
- Risk scores are not scientifically validated food-safety predictions.
- Automatic Kafka-to-Snowflake ingestion is not yet verified.
- External notifications are not implemented.
- Streamlit is the current dashboard interface.

## Overall Project Status

Core analytics, sensor simulation, dashboard, validation
and pipeline scripts have been developed.

Kafka-to-Snowflake integration, final data integration
and end-to-end testing remain pending.

**Current Status: Development in Progress**
