# Rossmann store controlling

Which stores carry the chain, what do promo days and holidays do to sales, and which stores are furthest off plan?

This is the official Rossmann Store Sales competition data. I took the CSVs from the fast.ai teaching archive. [Source and competition licence](data/README.md)

## What the data said

1,115 stores, 1,017,209 daily observations, 1 January 2013 to 31 July 2015. Recorded sales come to €5,873,180,623.

Promo days are the loudest thing in the file. Open promo days averaged €8,228.28. Regular open days averaged €5,929.41. That is a 38.8% difference, before anyone adjusts for the fact that promos are not handed out at random.

Against plan, 7,625 comparable store-months produced €1,356,384,650.00 of actual sales and €1,417,905,334.80 of modelled plan. Short by €61,520,684.80, or 4.3%.

## What I would do next

Retail controlling should look at stores 817, 169 and 91 first, starting with the €509,008.96 shortfall at 817. Before anyone acts on that, I would confirm opening days, promotion timing and any local disruption with the regional managers. The 8% growth target is a scenario I set, not something the business gave me.

![Controlling snapshot](screenshots/snapshot-1.png)

*All 1,115 stores and all training dates. Uplift compares open promo days with regular open days within each store type.*

![Plan versus actual snapshot](screenshots/snapshot-2.png)

*All eligible stores in January–July 2015, limited to store-months with complete observations in both comparison years.*

[Portfolio PDF](docs/rossmann-snapshot.pdf) · [Data source and preparation](data/README.md)

## Assumptions

- Daily sales run from 1 January 2013 to 31 July 2015 and join to the store and date dimensions. The test period is out. The plan joins to store and month.
- The 2015 plan is the same store-month in 2014 multiplied by 1.08. That 8% is my scenario, kept in [assumptions.json](tools/assumptions.json). Both years need a complete set of dated observations before the month counts. Variance is actual minus plan, and the percentage divides that by plan.
- Sales per open day divides recorded open-day sales by the number of open store-days I actually observed. Closed days and missing days stay separate, because they mean different things. Promo uplift compares open promo days with open regular days and uses regular-day sales per open day as the denominator.
- State-holiday uplift compares open state-holiday days with open days that are not state holidays. School holidays are on their own. Store mix, weekday and season can explain part of any of these comparisons, which is why I call them descriptive.

| Page | Decision it supports |
|---|---|
| Chain overview | Identify high- and low-volume stores for a first review. |
| Store performance | Choose comparable stores using type, assortment and competition distance. |
| Promotions and holidays | Decide where a closer analysis of trading patterns is warranted. |
| Plan vs actual | Prioritize store-month variances against the growth scenario. |
| Store detail | Use drillthrough to inspect daily trading and promotion timing for a flagged store. |

## Open and refresh

If the refresh reports that it cannot find the files, set the DataFolder parameter to the absolute path of this project's `data` folder.

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside [Rossmann.pbip](Rossmann.pbip). Open the PBIP in current Power BI Desktop.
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

The official-data refresh was verified on Power BI Desktop 2.161.851.0, and CSV preparation was verified on Node.js v24.24.0. All five report pages were opened in Desktop, including Store detail via drillthrough for store 817. Plan vs actual rendered a €61.52M shortfall and a 4.3% variance. The promo uplift chart rendered on the official data after the DAX variable fix. [Desktop promo-chart evidence](docs/desktop-promo-uplift.jpg)

Layout bounds and alt text were checked in the editable report definitions. The report uses no row-level security roles. Performance tuning and mobile layouts are out of scope for this package.

## CV line

Built a Power BI store controlling report with monthly plan-versus-actual variance, open-day promotion and holiday comparisons, and a store-level drillthrough.
