\set ON_ERROR_STOP on
SET search_path TO olist, public;

-- revenue
SELECT ROUND(SUM(CAST(ROUND(Price * 100) AS BIGINT))/100.0,2) AS revenue, COUNT(DISTINCT OrderId) AS orders, COUNT(*) AS items, ROUND(SUM(Freight),2) AS freight FROM fact_sales;

-- control
SELECT Metric, Value FROM data_quality ORDER BY Metric;

-- missing_keys
SELECT COUNT(*) AS missing FROM fact_sales f LEFT JOIN dim_order o ON o.OrderId=f.OrderId LEFT JOIN dim_product p ON p.ProductId=f.ProductId LEFT JOIN dim_seller s ON s.SellerId=f.SellerId WHERE o.OrderId IS NULL OR p.ProductId IS NULL OR s.SellerId IS NULL;

-- delivery
SELECT o.DelayBand AS band, COUNT(*) AS rated, ROUND(AVG(o.ReviewScore),3) AS rating FROM dim_order o WHERE o.Status='delivered' AND o.IsLate IS NOT NULL AND o.ReviewScore IS NOT NULL AND EXISTS (SELECT 1 FROM fact_sales f WHERE f.OrderId=o.OrderId) GROUP BY o.DelayBand ORDER BY MIN(o.DelayBandSort);

-- punctuality
SELECT COUNT(*) AS eligible, SUM(CAST(IsLate AS INTEGER)) AS late FROM dim_order o WHERE Status='delivered' AND IsLate IS NOT NULL AND EXISTS (SELECT 1 FROM fact_sales f WHERE f.OrderId=o.OrderId);

-- retention
WITH buyers AS (SELECT Customer, COUNT(*) AS orders FROM dim_order o WHERE EXISTS (SELECT 1 FROM fact_sales f WHERE f.OrderId=o.OrderId) GROUP BY Customer) SELECT COUNT(*) AS buyers, SUM(CASE WHEN orders>1 THEN 1 ELSE 0 END) AS repeat FROM buyers;

-- categories
SELECT p.Category AS category, ROUND(SUM(f.Price),2) AS revenue FROM fact_sales f JOIN dim_product p ON f.ProductId=p.ProductId GROUP BY p.Category ORDER BY SUM(f.Price) DESC LIMIT 10;

-- months
SELECT SUBSTR(CAST(o.OrderDate AS TEXT),1,7) AS month, ROUND(SUM(f.Price),2) AS revenue FROM fact_sales f JOIN dim_order o ON f.OrderId=o.OrderId GROUP BY SUBSTR(CAST(o.OrderDate AS TEXT),1,7) ORDER BY month;
