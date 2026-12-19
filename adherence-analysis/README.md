# Contact-center schedule adherence

Which teams, agents and half-hour intervals have the largest gaps between planned coverage and actual activity?

## Findings from the generated scenario

- The package has 32,400 scheduled intervals for 72 simulated agents across four teams.
- Overall adherence was 86.1%, against a 90% target. Conformance was 89.5%.
- 13:00 was the lowest-performing interval at 76.5%. Paid minutes reconcile to productive, idle and shrinkage minutes.

![Daily adherence snapshot](screenshots/snapshot-1.png)

[Portfolio PDF](docs/adherence-snapshot.pdf) · [Time-of-day snapshot](screenshots/snapshot-2.png) · [Generated data](data/README.md)

## Model and definitions

The fact has one row per agent, date and 30-minute interval. Four single-direction dimensions provide agent/team, calendar, time and actual status. Scheduled and actual statuses remain available at interval grain.

| Measure | Calculation |
|---|---|
| Adherence | Compatible activity with deviation of at most five minutes / scheduled minutes |
| Conformance | Compatible activity / scheduled minutes, regardless of the generated timing deviation |
| Shrinkage | Paid coaching, admin, break and meal-status minutes / paid minutes |
| Idle | Paid ready-idle minutes / paid minutes |
| Occupancy | Paid phone-activity minutes / paid minutes |

An interval gets full adherence credit when both tests pass. Ready-idle is compatible with a scheduled Phone block. Scheduled meals are unpaid and excluded from paid time; they remain in scheduled time for schedule matching. The demo defines occupancy against paid minutes. Use event overlaps and the business's occupancy denominator when applying the design to a real contact center.

The **Team Lead** role uses `USERPRINCIPALNAME()` to match a UPN in the agent dimension. In Desktop **View as**, select the role and test an example user such as `harbor.lead@example.com`. That user should see only Harbor, and an unmapped UPN should see no agents.

## Open and refresh

1. Keep the `.Report`, `.SemanticModel` and `data` folders alongside [Adherence.pbip](Adherence.pbip). Open the PBIP in current Power BI Desktop.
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

Built a Power BI contact-center adherence model using generated 30-minute intervals, with schedule and paid-time measures, interval heatmaps and team-based row-level security.
