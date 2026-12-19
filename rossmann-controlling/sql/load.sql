\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA IF NOT EXISTS rossmann;

CREATE TABLE rossmann.dim_month (Month TEXT, MonthKey BIGINT, PRIMARY KEY (MonthKey));
\copy rossmann.dim_month FROM 'data/dim_month.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE rossmann.dim_date (Date DATE, Year BIGINT, Month TEXT, MonthKey BIGINT, Weekday TEXT, WeekdayNo BIGINT, WeekStart DATE, PRIMARY KEY (Date));
\copy rossmann.dim_date FROM 'data/dim_date.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE rossmann.dim_store (Store BIGINT, StoreType TEXT, Assortment TEXT, CompetitionDistance BIGINT, DistanceBand TEXT, DistanceSort BIGINT, Promo2 BIGINT, PromoInterval TEXT, Promo2StartYear BIGINT, Promo2StartWeek BIGINT, PRIMARY KEY (Store));
\copy rossmann.dim_store FROM 'data/dim_store.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE rossmann.fact_store_day (Store BIGINT, Date DATE, Sales BIGINT, Customers BIGINT, Open BIGINT, Promo BIGINT, PromoDay TEXT, StateHoliday TEXT, Holiday TEXT, SchoolHoliday TEXT, PRIMARY KEY (Store,Date));
\copy rossmann.fact_store_day FROM 'data/fact_store_day.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE rossmann.plan (Store BIGINT, MonthKey BIGINT, Base2014 BIGINT, PlanSales NUMERIC, ComparableActual BIGINT, PRIMARY KEY (Store,MonthKey));
\copy rossmann.plan FROM 'data/plan.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE rossmann.dataset_info (Dataset TEXT);
\copy rossmann.dataset_info FROM 'data/dataset_info.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');
COMMIT;
