# Milestone 1 — Tableau draft

**Published link (submitted):**
https://public.tableau.com/app/profile/nikunj.kantaria/viz/StormImpactExplorerDraft/StormImpactExplorerDraft

(Workbook title on Tableau Public: "Storm Impact Explorer (Draft)". An earlier copy titled
"Storm_Impact_Draft" was published first and can be deleted from the profile.)

Published 2026-11-21 from Tableau Desktop Public Edition 2026.3.

**Team:** Ashvin Sharma, Nikunj Kantaria, Sahaj Singh (shown in the dashboard header).

## What the draft contains
| Sheet | Chart | Question it answers |
|---|---|---|
| Where | Filled state map, color = Impact Metric | Which states absorb the most damage / deaths? |
| Trend | Stacked bars by year, color = hazard group | Is impact rising, and which hazards drive the spikes? |
| Kill vs Destroy | Log-log scatter, one circle per NOAA event type | Which hazards kill vs. which destroy property? |
| Seasons | Hazard x month heatmap, shade = share of hazard's year | When does each hazard peak? |

Interactions: `Impact Metric` parameter (Damage / Deaths / Injuries / Events) drives every chart;
filter actions from the map and the Seasons heatmap filter the other sheets.

Screenshots: `draft1_published.png` (rendered from the live link), `draft1_dashboard.png` (Desktop).

## Rebuilding
`python tableau/build_twbx.py` regenerates the workbook XML from the cleaned CSV. Tableau Public
only opens/saves workbooks whose data is an **extract**, so after rebuilding: open it in Tableau
Desktop, Data > Storm Events 2016-2025 > Extract Data > Save Settings, File > Save, then open in
Tableau Public and File > Save to Tableau Public As.

## Planned changes for the final Dash version (for the report's "what changed" paragraph)
- Seasons heatmap (rectangular, Dec and Jan far apart) becomes a custom React + D3 radial
  "hazard clock" where the calendar wraps around, as a Dash custom component.
- File upload: charts are generated from any uploaded cleaned CSV or raw NOAA details file.
- Cross-filtering in every direction (map, scatter, clock) instead of two one-way filter actions.
- Data-driven takeaway titles that update with filters instead of static titles.
