\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA IF NOT EXISTS aq;

-- Hourly air-quality extract: one row per hour, UTC. Mirrors raw.air_quality_hourly in DuckDB.
CREATE TABLE aq.air_quality_hourly (ObservedAtUTC TIMESTAMP, PM25 DOUBLE PRECISION, PM10 DOUBLE PRECISION, NO2 DOUBLE PRECISION, O3 DOUBLE PRECISION, SO2 DOUBLE PRECISION, CO DOUBLE PRECISION, EuropeanAQI INTEGER, USAQI INTEGER, Dust DOUBLE PRECISION, PRIMARY KEY (ObservedAtUTC));
\copy aq.air_quality_hourly FROM 'data/raw/air_quality_hourly.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

-- Hourly weather extract: one row per hour, UTC. Mirrors raw.weather_hourly in DuckDB.
CREATE TABLE aq.weather_hourly (ObservedAtUTC TIMESTAMP, TemperatureC DOUBLE PRECISION, RelativeHumidityPct DOUBLE PRECISION, PrecipitationMm DOUBLE PRECISION, WindSpeedKmh DOUBLE PRECISION, WindDirectionDeg DOUBLE PRECISION, PRIMARY KEY (ObservedAtUTC));
\copy aq.weather_hourly FROM 'data/raw/weather_hourly.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');
COMMIT;
