\set ON_ERROR_STOP on
SET search_path TO aq, public;

-- Local time: the extract is UTC, Alexandria is UTC+2 with daylight saving in summer.
CREATE TEMPORARY VIEW hourly AS
SELECT
    a.ObservedAtUTC,
    (timezone('Africa/Cairo', a.ObservedAtUTC AT TIME ZONE 'UTC'))::timestamp AS LocalAt,
    (timezone('Africa/Cairo', a.ObservedAtUTC AT TIME ZONE 'UTC'))::date AS LocalDate,
    a.PM25, a.PM10, a.NO2, a.O3, a.EuropeanAQI, a.Dust, w.WindSpeedKmh, w.WindDirectionDeg
FROM air_quality_hourly a
LEFT JOIN weather_hourly w ON w.ObservedAtUTC = a.ObservedAtUTC;

-- coverage: expect 8760 hours over 365 local days, two of them shortened or lengthened by daylight saving
SELECT COUNT(*) AS hours, COUNT(DISTINCT LocalDate) AS days, MIN(LocalDate) AS first_day, MAX(LocalDate) AS last_day FROM hourly;

-- gaps: every local day must hold 23, 24 or 25 hours
SELECT COUNT(*) AS days_off_24 FROM (SELECT LocalDate, COUNT(*) AS n FROM hourly GROUP BY LocalDate) d WHERE n NOT IN (23, 24, 25);

-- missing_keys: every air-quality hour needs its weather row
SELECT COUNT(*) AS missing_weather FROM hourly WHERE WindSpeedKmh IS NULL;

-- totals: annual means
SELECT ROUND(AVG(PM25)::numeric, 2) AS pm25_mean, ROUND(AVG(PM10)::numeric, 2) AS pm10_mean, ROUND(AVG(NO2)::numeric, 2) AS no2_mean, ROUND(AVG(O3)::numeric, 2) AS ozone_mean FROM hourly;

-- daily: means, guideline breaches and dust hours per local day
CREATE TEMPORARY VIEW daily AS
SELECT
    LocalDate,
    COUNT(*) AS HoursObserved,
    AVG(PM25) AS PM25Mean,
    AVG(PM10) AS PM10Mean,
    COUNT(*) FILTER (WHERE Dust >= 50) AS DustHours,
    COUNT(*) FILTER (WHERE PM25 > 15) AS HoursOverPM25
FROM hourly GROUP BY LocalDate;

SELECT COUNT(*) AS days, COUNT(*) FILTER (WHERE PM25Mean > 15) AS days_over_pm25_guideline, COUNT(*) FILTER (WHERE PM10Mean > 45) AS days_over_pm10_guideline, COUNT(*) FILTER (WHERE DustHours > 0) AS days_with_dust FROM daily;

-- dust: hours at or above the threshold, and the wind sectors that carry them
SELECT COUNT(*) FILTER (WHERE Dust >= 50) AS dust_hours, COUNT(*) FILTER (WHERE Dust >= 50 AND (WindDirectionDeg >= 157.5 AND WindDirectionDeg < 292.5)) AS dust_hours_southwest FROM hourly;

-- episodes: contiguous runs of dust hours (gaps and islands)
WITH marked AS (
    SELECT ObservedAtUTC, Dust,
           SUM(CASE WHEN Dust >= 50 THEN 0 ELSE 1 END) OVER (ORDER BY ObservedAtUTC) AS island
    FROM hourly
), episodes AS (
    SELECT island, COUNT(*) AS duration_hours, MAX(Dust) AS peak_dust
    FROM marked WHERE Dust >= 50 GROUP BY island
)
SELECT COUNT(*) AS episodes, COALESCE(SUM(duration_hours), 0) AS episode_hours, COALESCE(MAX(duration_hours), 0) AS longest_episode FROM episodes;

-- worst days: the five highest daily means
SELECT LocalDate, ROUND(PM25Mean::numeric, 1) AS pm25_mean, ROUND(PM10Mean::numeric, 0) AS pm10_mean, DustHours FROM daily ORDER BY PM25Mean DESC LIMIT 5;

-- months: mean PM2.5 and guideline days
SELECT TO_CHAR(DATE_TRUNC('month', LocalDate), 'YYYY-MM') AS month, COUNT(*) AS days, ROUND(AVG(PM25Mean)::numeric, 1) AS pm25_mean, COUNT(*) FILTER (WHERE PM25Mean > 15) AS days_over_guideline FROM daily GROUP BY 1 ORDER BY 1;
