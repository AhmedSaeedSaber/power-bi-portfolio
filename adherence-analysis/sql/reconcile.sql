\set ON_ERROR_STOP on
SET search_path TO adherence, public;

-- totals
SELECT COUNT(*) AS slots, COUNT(DISTINCT AgentKey) AS agents, SUM(ScheduledMinutes) AS scheduled, SUM(ActualMinutes) AS actual, SUM(PaidMinutes) AS paid, SUM(AdheredMinutes) AS adhered, SUM(ConformedMinutes) AS conformed, SUM(ProductiveMinutes) AS productive, SUM(IdleMinutes) AS idle, SUM(ShrinkageMinutes) AS shrinkage FROM fact_interval_status;

-- missing_keys
SELECT COUNT(*) AS missing FROM fact_interval_status f LEFT JOIN dim_agent a ON a.AgentKey=f.AgentKey LEFT JOIN dim_date d ON d.Date=f.Date LEFT JOIN dim_interval i ON i.IntervalKey=f.IntervalKey LEFT JOIN dim_status s ON s.Status=f.ActualStatus WHERE a.AgentKey IS NULL OR d.Date IS NULL OR i.IntervalKey IS NULL OR s.Status IS NULL;

-- minutes
SELECT COUNT(*) AS bad_rows FROM fact_interval_status WHERE PaidMinutes<>ProductiveMinutes+IdleMinutes+ShrinkageMinutes OR AdheredMinutes>ConformedMinutes OR ConformedMinutes>ScheduledMinutes OR AdheredMinutes<0;

-- teams
SELECT a.Team AS team, SUM(f.AdheredMinutes) AS adhered, SUM(f.ScheduledMinutes) AS scheduled FROM fact_interval_status f JOIN dim_agent a ON a.AgentKey=f.AgentKey GROUP BY a.Team ORDER BY SUM(f.AdheredMinutes)*1.0/SUM(f.ScheduledMinutes) DESC;

-- intervals
SELECT i.Interval AS interval, SUM(f.AdheredMinutes) AS adhered, SUM(f.ScheduledMinutes) AS scheduled FROM fact_interval_status f JOIN dim_interval i ON i.IntervalKey=f.IntervalKey GROUP BY i.Interval ORDER BY SUM(f.AdheredMinutes)*1.0/SUM(f.ScheduledMinutes), i.Interval LIMIT 5;

-- weeks
SELECT d.WeekStart AS week, SUM(f.AdheredMinutes) AS adhered, SUM(f.ScheduledMinutes) AS scheduled FROM fact_interval_status f JOIN dim_date d ON d.Date=f.Date GROUP BY d.WeekStart ORDER BY d.WeekStart;
