# Ahmed Saeed | Power BI portfolio

I build operational and commercial reporting that helps teams decide what to investigate and what to change. Three of these projects prepare data, model it in Power BI, reconcile measures in PostgreSQL and turn the results into recommendations for a business owner. The fourth is a scheduled data pipeline: a public API into a warehouse, dbt models with tests, and a report generated from the models.

| Project | Business question | Stack |
|---|---|---|
| [Olist e-commerce](olist-powerbi/README.md) | Which categories and sellers warrant review, and how are delivery delays related to reviews and repeat purchasing? | Power BI, Power Query, DAX, Node.js, PostgreSQL |
| [Rossmann store controlling](rossmann-controlling/README.md) | Which stores are furthest below a comparable sales plan, and how do open-day sales vary with promotions and holidays? | Power BI, Power Query, DAX, Node.js, PostgreSQL |
| [Contact-center adherence](adherence-analysis/README.md) | Which teams and half-hour intervals need a change in scheduled coverage? | Power BI, Power Query, DAX, Node.js, PostgreSQL |
| [Alexandria air quality pipeline](alexandria-air-quality/README.md) | Which days and hours in Alexandria need a public-health advisory, and how much of the load is Saharan dust rather than local traffic? | Python, DuckDB, dbt, GitHub Actions, SQL |

## What is in each project

The three Power BI projects each include an editable PBIP, prepared local data and its preparation script, SQL load and reconciliation scripts, validation results, and a PDF snapshot with two PNG previews. The pipeline project includes its extraction scripts, dbt project and tests, a generated HTML and PDF report, and an independent validation script. The prepared CSVs and import caches are excluded from version control. The GitHub Actions workflows build synthetic inputs to exercise the same SQL scripts on PostgreSQL 18, and run the pipeline end to end on every push.

## Attribution and licence

- **Olist.** Brazilian E-Commerce Public Dataset by Olist, distributed under Creative Commons Attribution-NonCommercial-ShareAlike 4.0. [Source](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [Licence](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- **Rossmann.** Rossmann Store Sales competition data, Rossmann via Kaggle, 2015. The competition rules govern reuse. The local build used the original competition files from the fast.ai teaching archive. [Source](https://www.kaggle.com/competitions/rossmann-store-sales/data) · [Competition rules](https://www.kaggle.com/competitions/rossmann-store-sales/rules) · [Retrieval details](rossmann-controlling/data/README.md)
- **Adherence.** Synthetic schedules and activity based on the shape of contact-center adherence reporting, with no employer records. [Generation details](adherence-analysis/data/README.md)
- **Alexandria air quality.** Hourly CAMS air-quality and ERA5 weather values served by [Open-Meteo](https://open-meteo.com/), licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Source and retrieval](alexandria-air-quality/data/README.md)

## How to open

If the refresh reports that it cannot find the files, set the DataFolder parameter to the absolute path of this project's `data` folder.

1. Prepare the local CSVs using the selected project’s data README. Keep the `.Report`, `.SemanticModel` and `data` folders beside the PBIP and open it in Power BI Desktop.
2. Use **Home → Transform data → Edit parameters** to set **DataFolder** to that project’s absolute `data` path. Apply the change and select **Home → Refresh**. The parameter starts empty because the Power BI file connector requires an absolute path.
3. Select a page tab to explore the report. Use **Save as** in Desktop if you need a single-file `.pbix` copy.

The pipeline project is not a Power BI file. Run it with `python pipeline.py --all` from its folder; its README lists the dependencies and the output files.
