\set ON_ERROR_STOP on
BEGIN;
CREATE SCHEMA IF NOT EXISTS olist;

CREATE TABLE olist.dim_date (Date DATE, Year BIGINT, Month TEXT, MonthKey BIGINT, Weekday TEXT, WeekdayNo BIGINT, WeekStart DATE, PRIMARY KEY (Date));
\copy olist.dim_date FROM 'data/dim_date.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE olist.dim_customer (CustomerKey TEXT, Customer TEXT, City TEXT, State TEXT, RFMSegment TEXT, CustomerRank BIGINT, PRIMARY KEY (CustomerKey));
\copy olist.dim_customer FROM 'data/dim_customer.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE olist.dim_seller (SellerId TEXT, Seller TEXT, SellerState TEXT, PRIMARY KEY (SellerId));
\copy olist.dim_seller FROM 'data/dim_seller.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE olist.dim_product (ProductId TEXT, Product TEXT, Category TEXT, PRIMARY KEY (ProductId));
\copy olist.dim_product FROM 'data/dim_product.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE olist.dim_order (OrderId TEXT, CustomerKey TEXT, Customer TEXT, OrderDate DATE, ApprovedDate DATE, CarrierDate DATE, DeliveredDate DATE, EstimatedDate DATE, Status TEXT, DeliveryDays BIGINT, DeliveryBand TEXT, DeliveryBandSort BIGINT, DelayDays BIGINT, DelayBand TEXT, DelayBandSort BIGINT, IsLate BOOLEAN, ReviewScore BIGINT, CohortMonth TEXT, MonthsSinceFirst BIGINT, PRIMARY KEY (OrderId));
\copy olist.dim_order FROM 'data/dim_order.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8', FORCE_NULL (IsLate));

CREATE TABLE olist.fact_sales (OrderId TEXT, ItemNumber BIGINT, ProductId TEXT, SellerId TEXT, Price NUMERIC, Freight NUMERIC, PRIMARY KEY (OrderId,ItemNumber));
\copy olist.fact_sales FROM 'data/fact_sales.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');

CREATE TABLE olist.data_quality (Metric TEXT, Value NUMERIC, PRIMARY KEY (Metric));
\copy olist.data_quality FROM 'data/data_quality.csv' WITH (FORMAT CSV, HEADER, ENCODING 'UTF8');
COMMIT;
