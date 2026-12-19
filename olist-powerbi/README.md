# Olist e-commerce

Where does marketplace growth come from, how many buyers return, and how do delivery delays relate to ratings?

## Findings

- The in-scope 98,205 item-bearing orders generated R$13,496,408.43 in item revenue at R$137.43 per order.
- 3.0% of 94,989 distinct buyers placed at least two orders in the dataset.
- 93.2% of measured deliveries arrived by the estimate. Among delivered orders with a rating, those at least eight calendar days late averaged 1.70 out of 5 versus 4.29 for orders that arrived on time or early.

![Marketplace snapshot](screenshots/snapshot-1.png)

[Portfolio PDF](docs/olist-snapshot.pdf) · [Delivery snapshot](screenshots/snapshot-2.png) · [Data source and attribution](data/README.md)

## Model

The item fact joins to product and seller directly. The order dimension carries the delivery dates, delay bands, status and last review score at order grain. Customer and calendar filter through the order dimension. Relationships use single-direction filtering.

```text
dim_customer ─┐
              ├─ dim_order ─ fact_sales ─ dim_product
dim_date ─────┘                  └─────── dim_seller
```

## Decisions

- Revenue sums item prices before freight and excludes canceled orders. The package starts from 99,441 source orders. Order, review and customer measures cover orders with an included item.
- The committed delivery date is compared at calendar-day grain. Orders without known delivery and estimate dates are excluded from the on-time denominator. Reviews use the most recent answer timestamp, with creation time and ID used for ties.
- Retention uses Olist's repeatable customer ID. The cohort is the first in-scope item purchase month. Month 0 is the cohort denominator. Repeat rates use orders visible within context.
- RFM is fixed to the last purchase date in the source. Recency bands use 180 and 365 days. The valuable repeat groups require at least two orders and R$150 in lifetime item revenue.
- The three-state **South East** role is a portfolio demonstration for SP, RJ and MG. The source control values are public, unfiltered reconciliation totals.

## Open and refresh

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside [Olist.pbip](Olist.pbip). Open the PBIP in current Power BI Desktop.
2. Select **Home → Refresh** to populate the Import model. The model's **DataFolder** parameter points at the supplied local data directory. If the project is moved or extracted elsewhere, use **Home → Transform data → Edit parameters** to point it at the new absolute `data` path, then apply changes and refresh.
3. Select a page tab to explore the report. To create a single-file edition, open the project in Desktop and save a copy as a `.pbix`.

## SQL and validation

The Power BI Import model reads the prepared CSVs directly. The PostgreSQL scripts mirror those tables for independent checks. Run these commands from the project directory against a database with an empty target schema.

```powershell
psql -d portfolio_db -f sql/load.sql
psql -d portfolio_db -f sql/reconcile.sql
```

`load.sql` creates tables in one transaction. It stops if a target table already exists. [Validation results](docs/validation.json) record independent SQLite checks of the delivered CSVs, including grain constraints and missing relationship keys. The same load and reconciliation scripts ran successfully in [an isolated PostgreSQL 18 database](docs/postgresql-check.txt). The PDF and PNG images are static snapshots derived from the reconciled extracts.

## Desktop verification

The project refreshed and rendered in Power BI Desktop. The bundle includes the saved model cache.

Full interaction, role, performance and mobile-layout testing remains pending.

## CV line

Built an Olist Power BI model from 99,441 source orders, with delivery and customer-retention analysis, DAX time intelligence, seller drillthrough and SQL reconciliation.
