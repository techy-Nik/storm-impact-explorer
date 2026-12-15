# Storm Impact Explorer

**Where, when and which severe-weather hazards hurt U.S. states — a Dash app for state emergency-management directors.**

NJIT Data Visualization final group project by **Ashvin Sharma, Nikunj Kantaria and Sahaj Singh**.

- **Live app:** https://storm-impact-explorer.onrender.com (free plan: after 15 idle minutes it sleeps, so the first load can take about a minute)
- **Video walkthrough (7:52):** https://drive.google.com/file/d/1fWNfzg2j1csnoXBbszqg_vVdae6LLrnF/view?usp=sharing
- **Tableau draft (Milestone 1):** https://public.tableau.com/app/profile/nikunj.kantaria/viz/StormImpactExplorerDraft/StormImpactExplorerDraft

![Storm Impact Explorer](docs/app_overview.png)

## What it does
A state emergency-management director decides where to pre-position crews and supplies, which hazards get
preparedness money, and which months to staff up. The app answers four questions, one chart each:

| Chart | Question |
|---|---|
| U.S. state map | Which states absorb the most damage, deaths or injuries? |
| Yearly trend by hazard | Is impact rising, and which hazards cause the spikes? |
| Kill vs. destroy scatter | Which hazards kill people and which destroy property? |
| Hazard clock (custom React + D3 component) | In which months does each hazard peak? |

A metric switch (damage, deaths, injuries, events) and a year slider drive every chart. Clicking a state,
a hazard or a month filters the other charts. Every chart is built from the uploaded file.

## Run it locally
Requires Python 3.11 or newer.

```bash
git clone https://github.com/techy-Nik/storm-impact-explorer.git
cd storm-impact-explorer
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:8050. The bundled dataset loads by default; use **Upload** to load your own file.

## Upload formats
1. **Cleaned file** in this project's schema, e.g. `data/storm_events_2016_2025.csv`
   (needs at least `year, month, state, event_type, deaths, injuries, total_damage_usd`).
2. **Raw NOAA files:** one or more `StormEvents_details-ftp_v1.0_dYYYY_cYYYYMMDD.csv` or `.csv.gz` from
   https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/. They're cleaned on upload with the same
   steps as below.

## Data
- **Source:** NOAA National Centers for Environmental Information (NCEI), Storm Events Database,
  https://www.ncei.noaa.gov/stormevents/ (also listed on Data.gov).
- **License:** U.S. Government work, public domain.
- **File:** `data/storm_events_2016_2025.csv`, 37,987 rows by 21 columns.
- **Cleaning** (`scripts/clean_data.py`, logic in `storm_data.py`):
  - Start from 655,087 raw rows in 10 yearly files.
  - Keep the 50 states and DC.
  - Convert damage strings like `25.00K` or `1.5M` to dollars.
  - Add direct and indirect deaths and injuries.
  - Keep "significant" events (at least $25,000 of damage, or any death or injury).
  - Group about 55 NOAA event types into 9 hazard groups.
  - Add the Census region, the season and the duration.

Rebuild the dataset from scratch:
```bash
python scripts/download_raw.py   # ~140 MB into data/raw/
python scripts/clean_data.py     # writes data/storm_events_2016_2025.csv and prints the cleaning log
```

## Repository layout
```
app.py                 Dash app (layout + callbacks)
Dockerfile, render.yaml  hosting (Render free web service)
storm_data.py          loading, cleaning, upload parsing, aggregations
storm_clock/           built custom Dash component (Python wrapper + JS bundle)
components/hazard_clock/  React + D3 source of the custom component
scripts/               data download and cleaning
data/                  cleaned dataset
tableau/               Milestone 1 Tableau draft
report/                IEEE report (LaTeX)
video/                 video script
TEAM_TASKS.md          who does what
```

## Team
Ashvin Sharma, Nikunj Kantaria, Sahaj Singh. Each member's contribution is in `CONTRIBUTIONS.md`.
