# Rossmann store controlling

Which stores carry the chain, how do observable sales differ on promo days and holidays, and which stores are furthest off plan?

**Generated Rossmann-style demo.** The official competition requires Kaggle sign-in and acceptance of its rules. The supplied charts and totals describe the demo.

## Findings from the loaded data

- 84 stores have 79,128 observations from 2013-01-01 through 2015-07-31.
- Open promo days averaged €7,465.56 in sales, compared with €5,755.35 on regular open days, a descriptive difference of 29.7%.
- Comparable actual sales were €96,416,681.00 against €99,414,960.12 of modeled plan across 588 store-months. Variance was -3.0%.

![Controlling snapshot](screenshots/snapshot-1.png)

[Portfolio PDF](docs/rossmann-snapshot.pdf) · [Plan snapshot](screenshots/snapshot-2.png) · [Data source and replacement instructions](data/README.md)

## Model and assumptions

- Daily sales join to the store and date dimensions. The planning fact joins to store and a unique month dimension. Month filters flow to actuals through the date dimension.
- Plan equals the corresponding 2014 store-month sales multiplied by 1.08. The comparison is for January through July 2015 and uses store-months with a full set of observations in both years. The target is a portfolio scenario.
- Open-day averages use observed open store-days. Promotion comparisons are descriptive and can reflect store mix, weekday and seasonal effects. Closed observations and missing days have different meanings.
- Store data includes type, assortment and competition distance bands. On Store performance, right-click a store in the comparison table to open the store drillthrough.

## Open and refresh

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside [Rossmann.pbip](Rossmann.pbip). Open the PBIP in current Power BI Desktop.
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

Built a Power BI store controlling report with monthly plan-versus-actual variance, open-day promotion and holiday comparisons, and a store-level drillthrough using generated Rossmann-style data.
