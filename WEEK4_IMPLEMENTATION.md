# AtmoSync - Week 4 Implementation

## 1. Advanced Spoilage Risk Analysis
- Temperature risk score
- Humidity risk score
- Vibration risk score
- Exposure risk score
- Combined spoilage risk score
- Risk classification: Low, Medium, High, Critical

## 2. Net Arbitrage Margin
- Expected revenue calculation
- Purchase cost calculation
- Transportation cost calculation
- Estimated spoilage loss
- Total operational cost
- Net arbitrage margin
- Profitability classification

## 3. Kafka to Snowflake Integration
- Kafka consumer for sensor readings
- Snowflake OAuth connection
- Automatic sensor data ingestion
- MERGE-based duplicate prevention
- Error handling and offset management

## 4. dbt Pipeline Automation
- PowerShell pipeline script
- dbt build execution
- Pipeline logging
- Windows Task Scheduler configuration pending

## 5. Pending Improvements
- Slack and Email Alerts
- Apache Superset Dashboard
- Final End-to-End Testing

## Note
Sensor readings, commodity prices and financial assumptions
currently use prototype/mock data.
All new implementations require final validation.

## Automated dbt Pipeline Script

- Created a PowerShell automation script.
- Configured the project directory.
- Added automatic log directory creation.
- Configured timestamp-based pipeline log files.
- Added dbt build execution.
- Added error handling for pipeline failures.
- Added execution transcript logging.

Status: Script configured; execution testing pending.
