# Ahmed Saeed | Power BI portfolio

I build operational and commercial reporting that helps teams decide what to investigate and what to change. These three projects show how I prepare data, model it in Power BI, reconcile measures in PostgreSQL and turn the results into recommendations for a business owner.

| Project | Business question | Stack |
|---|---|---|
| [Olist e-commerce](olist-powerbi/README.md) | Which categories and sellers warrant review, and how are delivery delays related to reviews and repeat purchasing? | Power BI, Power Query, DAX, Node.js, PostgreSQL |
| [Rossmann store controlling](rossmann-controlling/README.md) | Which stores are furthest below a comparable sales plan, and how do open-day sales vary with promotions and holidays? | Power BI, Power Query, DAX, Node.js, PostgreSQL |
| [Contact-center adherence](adherence-analysis/README.md) | Which teams and half-hour intervals need a change in scheduled coverage? | Power BI, Power Query, DAX, Node.js, PostgreSQL |

## What is in each project

Each project includes an editable PBIP, prepared local data and its preparation script, SQL load and reconciliation scripts, validation results, and a PDF snapshot with two PNG previews. The prepared CSVs and import caches are excluded from version control. The GitHub Actions workflow builds synthetic inputs to exercise the same SQL scripts on PostgreSQL 18.

## Attribution and licence

- **Olist.** Brazilian E-Commerce Public Dataset by Olist, distributed under Creative Commons Attribution-NonCommercial-ShareAlike 4.0. [Source](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [Licence](https://creativecommons.org/licenses/by-nc-sa/4.0/)
- **Rossmann.** Rossmann Store Sales competition data, Rossmann via Kaggle, 2015. The competition rules govern reuse. The local build used the original competition files from the fast.ai teaching archive. [Source](https://www.kaggle.com/competitions/rossmann-store-sales/data) · [Competition rules](https://www.kaggle.com/competitions/rossmann-store-sales/rules) · [Retrieval details](rossmann-controlling/data/README.md)
- **Adherence.** Synthetic schedules and activity based on the shape of contact-center adherence reporting, with no employer records. [Generation details](adherence-analysis/data/README.md)

## How to open

If the refresh reports that it cannot find the files, set the DataFolder parameter to the absolute path of this project's `data` folder.

1. Prepare the local CSVs using the selected project’s data README. Keep the `.Report`, `.SemanticModel` and `data` folders beside the PBIP and open it in Power BI Desktop.
2. Use **Home → Transform data → Edit parameters** to set **DataFolder** to that project’s absolute `data` path. Apply the change and select **Home → Refresh**. The parameter starts empty because the Power BI file connector requires an absolute path.
3. Select a page tab to explore the report. Use **Save as** in Desktop if you need a single-file `.pbix` copy.
