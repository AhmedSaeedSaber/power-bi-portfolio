# Contact-center schedule adherence

## About this data

The intervals are synthetic. They are modelled on the adherence reporting I build and maintain at work — scheduled versus actual status, paid and unpaid time, shrinkage and occupancy — with no employer data used or reproduced. It is here so the model and the measures can be read and tested without exposing a real operation.

Which teams, agents and half-hour intervals have the biggest gap between what was planned and what actually happened?

## What the scenario showed

The package holds 32,400 scheduled intervals for 72 simulated agents across four teams.

Adherence came out at 86.1% against a 90% target, and conformance at 89.5%. The worst interval of the day was 13:00, at 76.5%. Paid minutes reconcile to productive, idle and shrinkage minutes, which is the check I would want before trusting any of the rest.

## What I would do next

Start with Summit at 13:00. Adherence there was 72.7% in the simulation. I would ask the supervisor to look at break and coaching overlaps before changing anything, then pilot moving one flexible activity out of that half hour and compare adherence and phone coverage the following week.

![Daily adherence snapshot](screenshots/snapshot-1.png)

*Daily coverage measures and team adherence against the 90% target. All dates, teams and agents are included.*

![Time-of-day snapshot](screenshots/snapshot-2.png)

*The five lowest-adherence half-hours over the complete five-week simulation, with all teams included.*

[Portfolio PDF](docs/adherence-snapshot.pdf) · [Generated data](data/README.md)

## Assumptions

The generated period runs from 5 October through 8 November 2026. The fact contains one row per agent, date and scheduled 30-minute interval. Unscheduled intervals and employers’ operational records are excluded. Four single-direction dimensions provide agent/team, calendar, time and actual status. Scheduled and actual statuses remain available at interval grain.

| Measure | Calculation |
|---|---|
| Adherence | Compatible activity with deviation of at most five minutes / scheduled minutes |
| Conformance | Compatible activity / scheduled minutes, regardless of the generated timing deviation |
| Shrinkage | Paid coaching, admin, break and meal-status minutes / paid minutes |
| Idle | Paid ready-idle minutes / paid minutes |
| Occupancy | Paid phone-activity minutes / paid minutes |

An interval gets full adherence credit when both tests pass. Ready-idle is compatible with a scheduled Phone block. Scheduled meals are unpaid and excluded from paid time; they remain in scheduled time for schedule matching. The demo defines occupancy against paid minutes. Use event overlaps and the business's occupancy denominator when applying the design to a real contact center.

The **Team Lead** role uses `USERPRINCIPALNAME()` to match a UPN in the agent dimension. In Desktop **View as**, select the role and test an example user such as `harbor.lead@example.com`. That user should see only Harbor, and an unmapped UPN should see no agents.

| Page | Decision it supports |
|---|---|
| Daily | Identify the teams and agents whose scheduled coverage needs review for a date or shift. |
| Time of day | Choose recurring weekday and interval gaps for a scheduling pilot. |

## Open and refresh

If the refresh reports that it cannot find the files, set the DataFolder parameter to the absolute path of this project's `data` folder.

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside [Adherence.pbip](Adherence.pbip). Open the PBIP in current Power BI Desktop.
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

Refresh was verified on Power BI Desktop 2.161.851.0. Both report pages were reviewed in Desktop, and Node.js v24.24.0 was used for data preparation checks. The illustrative **Team Lead** role returned no rows for an unmapped Desktop session. The mapped-user case remains untested in Desktop because the simulator did not accept automated entry of the test identity. [Desktop verification evidence](docs/desktop-verification.md)

Performance tuning and mobile layouts are out of scope for this package.

## CV line

Built a Power BI contact-center adherence model using generated 30-minute intervals, with schedule and paid-time measures, interval heatmaps and team-based row-level security.
