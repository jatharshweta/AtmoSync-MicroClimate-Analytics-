# AtmoSync - Changelog

## December 2026

### Added
- Advanced spoilage risk scoring model
- Temperature, humidity and vibration risk factors
- Exposure risk calculation
- Container-level risk classification
- Net arbitrage margin calculation
- Estimated purchase and transportation costs
- Estimated spoilage loss calculation
- Container rerouting recommendations
- Sensor data validation script
- Missing-value and duplicate detection
- Numeric and sensor range validation
- Sensor validation report generation
- PowerShell pipeline automation script
- Pipeline timestamp-based logging
- Dashboard data quality summary cards
- Sensor-wise alert summary
- Updated Streamlit dashboard styling
- Updated project README and status documentation

### Updated
- Kafka Producer with input validation and delivery acknowledgement
- Kafka Consumer with Snowflake ingestion logic
- Week 4 implementation documentation
- Project status documentation

### Pending Core Development
- Complete Kafka-to-Snowflake integration
- Final dbt and Snowflake data integration
- Complete dashboard data integration
- Final project documentation updates

### Future Enhancements
- Physical IoT sensor integration
- Windows Task Scheduler configuration
- Slack and Email notifications
- Snowflake performance benchmarking
- Apache Superset deployment
- Live agricultural market-price integration

### Project Limitations
- Sensor readings are simulated prototype data.
- Commodity prices and financial inputs use mock data.
- Risk thresholds and spoilage percentages are prototype assumptions.
- Kafka-to-Snowflake end-to-end integration is not yet verified.
- External notifications are not implemented.

### Testing Status
Final end-to-end testing will be performed after development is complete.
