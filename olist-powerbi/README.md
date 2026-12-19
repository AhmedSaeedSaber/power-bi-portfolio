# Olist e-commerce

I wanted to know where growth on this marketplace came from, how many buyers came back, and what a late delivery does to a rating.

## What the data said

The 98,205 item-bearing orders in scope brought in R$13,496,408.43 of item revenue, which is R$137.43 an order. Repeat buying is rare: 3.0% of the 94,989 distinct buyers placed more than one order.

Delivery promises mostly hold. 93.2% of measured deliveries arrived by the estimate. When they slip, the rating falls hard. Among delivered orders with a rating, the ones eight or more days late averaged 1.70 out of 5. Orders that arrived on time or early averaged 4.29.

## What I would do next

Start with Health and Beauty, the biggest category by item revenue, and drill into sellers from there to see where the late deliveries cluster. Before changing a delivery promise or going after one seller, I would check order volume, buyer state and whether the promised dates were realistic in the first place.

![Marketplace snapshot](screenshots/snapshot-1.png)

*Marketplace totals and leading categories by item revenue across all in-scope purchase dates and states.*

![Delivery snapshot](screenshots/snapshot-2.png)

*Mean latest review by delay band across delivered orders with a rating and known actual and estimated delivery dates. All in-scope states and years are included.*

[Portfolio PDF](docs/olist-snapshot.pdf) · [Data source and attribution](data/README.md)

## Model

The item fact joins to product and seller directly. The order dimension carries the delivery dates, delay bands, status and last review score at order grain. Customer and calendar filter through the order dimension. Relationships use single-direction filtering.

```text
dim_customer ─┐
              ├─ dim_order ─ fact_sales ─ dim_product
dim_date ─────┘                  └─────── dim_seller
```

## Assumptions

- The calendar spans 2016–2018 and the in-scope purchases run from 4 September 2016 through 3 September 2018. Revenue sums item prices before freight and excludes canceled orders. The package starts from 99,441 source orders. Order, review and customer measures cover orders with an included item.
- Average order value divides item revenue by distinct in-scope orders. Repeat rate divides repeat buyers by distinct buyers in context. The overview category selector ranks by the selected Revenue, Orders or AOV metric.
- The committed delivery date is compared at calendar-day grain. Orders without known delivery and estimate dates are excluded from the on-time denominator. Reviews use the most recent answer timestamp, with creation time and ID used for ties.
- Retention uses Olist's repeatable customer ID. The cohort is the first in-scope item purchase month. Month 0 is the cohort denominator. Repeat rates use orders visible within context.
- RFM is fixed to the last purchase date in the source. Recency bands use 180 and 365 days. The valuable repeat groups require at least two orders and R$150 in lifetime item revenue.
- The three-state **South East** role is a portfolio demonstration for SP, RJ and MG. The source control values are public, unfiltered reconciliation totals.

| Page | Decision it supports |
|---|---|
| Overview | Identify the trend and choose categories or states for a closer review. |
| Sales and categories | Prioritize product and category performance follow-up. |
| Delivery and satisfaction | Identify delivery-delay bands associated with poor ratings. |
| Sellers | Choose sellers for an operational review. |
| Customers and retention | Find retention cohorts or customer segments worth investigating. |
| Seller orders | Trace an issue to individual seller orders via drillthrough. |
| Data quality | Reconcile revenue and review source exclusions before acting. |
| Category tooltip | Check category context without switching pages. |

## Open and refresh

If the refresh reports that it cannot find the files, set the DataFolder parameter to the absolute path of this project's `data` folder.

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside [Olist.pbip](Olist.pbip). Open the PBIP in current Power BI Desktop.
2. Use **Home → Transform data → Edit parameters** to set **DataFolder**, then apply changes and select **Home → Refresh**.
3. Select a page tab to explore the report. To create a single-file edition, open the project in Desktop and save a copy as a `.pbix`.

**DataFolder** starts empty. In a relocated PBIP test, Power BI Desktop rejected the relative `data` path because the file connector requires an absolute path. The first unconfigured refresh shows a setup message.

## SQL and validation

The Power BI Import model reads the prepared CSVs directly. The PostgreSQL scripts mirror those tables for independent checks. Run these commands from the project directory against a database with an empty target schema.

```powershell
psql -d portfolio_db -f sql/load.sql
psql -d portfolio_db -f sql/reconcile.sql
```

`load.sql` creates tables in one transaction. It stops if a target table already exists. [Validation results](docs/validation.json) record independent SQLite checks of the delivered CSVs, including grain constraints and missing relationship keys. The same load and reconciliation scripts ran successfully in [an isolated PostgreSQL 18 database](docs/postgresql-check.txt). The PDF and PNG images are static snapshots derived from the reconciled extracts.

## What is verified

Refresh was verified on Power BI Desktop 2.161.851.0 and the data checks ran on Node.js v24.24.0. In Desktop, the category chart switched leaders and units correctly across Revenue, Orders and AOV. **View as** verified the three-state filter on the illustrative **South East** role. User assignment is outside this static role’s scope. [Desktop verification evidence](docs/desktop-verification.md)

All eight pages were reviewed in Desktop, including the category tooltip and seller order drillthrough. Layout bounds and alt text were also checked in the editable report definitions. Performance tuning and mobile layouts are out of scope for this package.

## CV line

Built an Olist Power BI model from 99,441 source orders, with delivery and customer-retention analysis, DAX time intelligence, seller drillthrough and SQL reconciliation.
