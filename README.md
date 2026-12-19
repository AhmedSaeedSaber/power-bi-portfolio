# Power BI portfolio — Ahmed Saber

Data analyst and BI specialist (Power BI, DAX, SQL, Python), currently Senior Data Analyst in a BPO operation. These three projects are the work I would show a hiring manager: each one starts from a business question, builds a proper dimensional model, and ships with the checks that let someone else verify the numbers.

| Project | Business question | Stack |
|---|---|---|
| [Olist e-commerce](olist-powerbi/) | Where does marketplace growth come from, how many buyers come back, and how do delivery delays relate to ratings? | Power BI, DAX, Power Query, PostgreSQL, Node |
| [Rossmann store controlling](rossmann-controlling/) | Which stores carry the chain, how do promo days differ, and which stores are furthest off plan? | Power BI, DAX, plan-versus-actual modelling |
| [Contact-centre adherence](adherence-analysis/) | Which teams, agents and half-hour intervals have the largest gaps between planned coverage and actual activity? | Power BI, DAX, row-level security, interval modelling |

## What is in each project

- An editable Power BI project (`.pbip` with the report and semantic model as source, not a binary `.pbix`).
- Prepared data, plus the script that rebuilds it from the source.
- PostgreSQL `load.sql` and `reconcile.sql`, with the recorded reconciliation output.
- `docs/validation.json`: independent checks of grain, keys and totals.
- A two-page PDF snapshot and PNG images of each report page.
- A README that states the question, the findings, the model decisions and the CV line.

## How to open a project

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside the `.pbip`.
2. Open the `.pbip` in current Power BI Desktop and select **Home → Refresh**.
3. If you move the folder, repoint the **DataFolder** parameter under **Transform data → Edit parameters**.

The Olist data files are not committed here: they are the third-party Kaggle dataset (below) and are rebuilt with `node tools/prepare.mjs olist "<folder with the Kaggle CSVs>" data`.

## Data and attribution

- **Olist** — *Brazilian E-Commerce Public Dataset by Olist*, via Kaggle, © Olist under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The prepared extracts are shared under the same licence.
- **Rossmann** — the official *Rossmann Store Sales* dataset, via Kaggle, used under its competition rules for non-commercial portfolio work.
- **Contact-centre adherence** — synthetic. The intervals are modelled on the adherence reporting I build and maintain at work, with no employer data used or reproduced.

## Notes on the models

All three use a star schema with a marked date table, measures held in a dedicated `_Measures` table, and single-direction relationships. Two of them demonstrate row-level security. The reconciliation scripts are the same checks I would run before signing off a report: totals, grain, missing keys and denominator counts.
