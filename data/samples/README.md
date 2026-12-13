# Test files for the upload

Small files for testing the upload on the live app: https://storm-impact-explorer.onrender.com
(the free host sleeps, so the first load can take about a minute).

**How:** download a file from this folder (open it on GitHub, then click the download button), drag it onto the
**Data file** box in the app, and check the green or red message under the box.
Click **Use the bundled 2016–2025 data** to go back to the full dataset.

| File | What it tests | What you should see |
|---|---|---|
| `cleaned_2023_2025.csv` (1.6 MB) | A file already in our cleaned format | ✓ "Loaded 11,304 events." The year slider becomes 2023–2025, and the map title says **Florida has the most damage: $8.1B (22% of the total, 2023–2025)**. |
| `raw_noaa_2025_gulf_states.csv.gz` (2 MB) | A raw NOAA file, gzipped, cleaned by the app on upload. The rows are unchanged from NOAA's 2025 details file, keeping Texas, Louisiana, Mississippi, Alabama and Florida. | ✓ "Raw NOAA file detected: cleaned 11,762 rows to 650 significant events." The map shows only those 5 states, the slider is 2025 only, and the map title says **Texas has the most damage: $492M (83% of the total, 2025)**. |
| `not_storm_data.csv` | A file that isn't storm data | ⚠ A red message listing the missing columns. The charts keep showing the previous data. |

After an upload, try a click or two. For example, click a state on the map and check that the other charts and
the titles change. Everything on the page is built from the file you uploaded.

You can also test with full raw NOAA files (one per year, 10-16 MB each) from
https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/ (`StormEvents_details-ftp_v1.0_dYYYY_...csv.gz`).
A full year takes about 15 seconds to clean on the free host.

Source of all samples: NOAA NCEI Storm Events Database, public domain.
