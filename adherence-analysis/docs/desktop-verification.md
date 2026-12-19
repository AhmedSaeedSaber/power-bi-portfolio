# Adherence Desktop verification

Power BI Desktop 2.161.851.0. Daily and Time of day rendered after configuring the relocated verification copy with an absolute data path. Daily showed 86.1% adherence and 89.5% conformance. The Time of day table showed 13:00 as the lowest interval at 76.5%. The table title describes its lowest-first ordering.

## Refresh setup

A relocated copy with `DataFolder = "data"` failed because the file connector requires an absolute path. A second relocated copy with the shipped empty parameter displayed the setup message below.

![Power BI refresh dialog instructing the reader to set DataFolder to the project’s absolute data path](datafolder-setup.jpg)

## Team Lead role

| Case | Expected result | Observed result |
|---|---|---|
| Desktop session without a synthetic team-lead mapping | Blank metrics and zero agent rows | Desktop **View as → Team Lead** showed blank metrics and an empty agent table. |
| `harbor.lead@example.com` | Harbor only, 18 agents and 243,000 scheduled minutes | The source mapping confirms the expected Harbor scope. The mapped user remains untested in Desktop **View as** because the simulator did not accept automated entry of the UPN. |

![Power BI Desktop showing an empty Daily dashboard when Team Lead is applied to the unmapped session](rls-unmapped-session.jpg)
