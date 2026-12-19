\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA IF NOT EXISTS adherence;

CREATE TABLE adherence.dim_date (Date DATE, Year BIGINT, Month TEXT, MonthKey BIGINT, Weekday TEXT, WeekdayNo BIGINT, WeekStart DATE, PRIMARY KEY (Date));
\copy adherence.dim_date FROM 'data/dim_date.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE adherence.dim_agent (AgentKey BIGINT, Agent TEXT, Team TEXT, LeadUPN TEXT, PRIMARY KEY (AgentKey));
\copy adherence.dim_agent FROM 'data/dim_agent.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE adherence.dim_interval (IntervalKey BIGINT, Interval TEXT, Hour TEXT, HourSort BIGINT, PRIMARY KEY (IntervalKey));
\copy adherence.dim_interval FROM 'data/dim_interval.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE adherence.dim_status (Status TEXT, StatusGroup TEXT, PRIMARY KEY (Status));
\copy adherence.dim_status FROM 'data/dim_status.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE adherence.fact_interval_status (AgentKey BIGINT, Date DATE, IntervalKey BIGINT, ScheduledStatus TEXT, ActualStatus TEXT, ScheduledMinutes BIGINT, ActualMinutes BIGINT, PaidMinutes BIGINT, DeviationMinutes BIGINT, AdheredMinutes BIGINT, ConformedMinutes BIGINT, ProductiveMinutes BIGINT, IdleMinutes BIGINT, ShrinkageMinutes BIGINT, PRIMARY KEY (AgentKey,Date,IntervalKey));
\copy adherence.fact_interval_status FROM 'data/fact_interval_status.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');
COMMIT;
