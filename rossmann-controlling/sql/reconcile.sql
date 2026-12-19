\set ON_ERROR_STOP on
SET search_path TO rossmann, public;

-- totals
SELECT COUNT(*) AS records, COUNT(DISTINCT Store) AS stores, MIN(Date) AS first_date, MAX(Date) AS last_date, SUM(Sales) AS sales, SUM(Customers) AS customers, SUM(Open) AS open_days FROM fact_store_day;

-- missing_keys
SELECT COUNT(*) AS missing FROM fact_store_day f LEFT JOIN dim_store s ON s.Store=f.Store LEFT JOIN dim_date d ON d.Date=f.Date WHERE s.Store IS NULL OR d.Date IS NULL;

-- plan
SELECT COUNT(*) AS matched_store_months, ROUND(SUM(PlanSales),2) AS plan, SUM(ComparableActual) AS actual, ROUND(SUM(ComparableActual-PlanSales),2) AS variance, MAX(ABS(PlanSales-ROUND(Base2014*1.08,2))) AS max_plan_difference FROM plan;

-- plan_matches
WITH observed AS (SELECT Store,SUBSTR(CAST(Date AS TEXT),1,4) AS y,CAST(SUBSTR(CAST(Date AS TEXT),6,2) AS INTEGER) AS month,SUM(Sales) AS Sales FROM fact_store_day WHERE Date>='2014-01-01' AND Date<'2015-08-01' GROUP BY Store,SUBSTR(CAST(Date AS TEXT),1,4),CAST(SUBSTR(CAST(Date AS TEXT),6,2) AS INTEGER)) SELECT COUNT(*) AS mismatches FROM plan p LEFT JOIN observed b ON b.Store=p.Store AND b.y='2014' AND b.month=p.MonthKey-201500 LEFT JOIN observed a ON a.Store=p.Store AND a.y='2015' AND a.month=p.MonthKey-201500 WHERE b.Sales IS NULL OR a.Sales IS NULL OR b.Sales<>p.Base2014 OR a.Sales<>p.ComparableActual;

-- promo
SELECT f.Promo AS promo, COUNT(*) AS days, ROUND(AVG(f.Sales),2) AS sales_per_day FROM fact_store_day f WHERE f.Open=1 GROUP BY f.Promo ORDER BY f.Promo;

-- types
SELECT s.StoreType AS store_type, ROUND(AVG(CASE WHEN f.Promo=1 THEN f.Sales END),2) AS promo, ROUND(AVG(CASE WHEN f.Promo=0 THEN f.Sales END),2) AS regular FROM fact_store_day f JOIN dim_store s ON s.Store=f.Store WHERE f.Open=1 GROUP BY s.StoreType ORDER BY s.StoreType;

-- months
SELECT m.Month AS month, SUM(p.ComparableActual) AS actual, ROUND(SUM(p.PlanSales),2) AS plan FROM plan p JOIN dim_month m ON p.MonthKey=m.MonthKey GROUP BY m.Month ORDER BY m.Month;
