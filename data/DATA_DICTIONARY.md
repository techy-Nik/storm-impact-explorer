# Data dictionary — data/storm_events_2016_2025.csv

OWNER: Ashvin. For each column, fill in:
- **Type:** Categorical / Ordinal / Quantitative / Temporal / Spatial.
- **Key or value:** a key identifies a row or a group; a value is measured.
- **Description:** one line.

This table becomes the attribute table in the report (`report/sections/02_dataset.tex`).

"From NOAA column" shows where each column comes from (see `clean_raw_noaa()` in `storm_data.py`).
NOAA's official meaning of every raw column is in the Storm Data bulk CSV format guide:
https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf

| Attribute | From NOAA column | Type | Key / value | Description |
|---|---|---|---|---|
| event_id | EVENT_ID | | | |
| begin_date | BEGIN_DATE_TIME (date part) | | | |
| year | from BEGIN_DATE_TIME | | | |
| month | from BEGIN_DATE_TIME | | | |
| season | derived from month (Dec-Feb = Winter, ...) | | | |
| state | STATE | | | |
| state_abbr | derived from state | | | |
| region | derived: U.S. Census region of the state | | | |
| county_zone | CZ_NAME | | | |
| event_type | EVENT_TYPE | | | |
| hazard_group | derived: our 9 groups of event types (`HAZARD_GROUPS`) | | | |
| deaths | DEATHS_DIRECT + DEATHS_INDIRECT | | | |
| injuries | INJURIES_DIRECT + INJURIES_INDIRECT | | | |
| property_damage_usd | DAMAGE_PROPERTY ("25.00K" -> 25000) | | | |
| crop_damage_usd | DAMAGE_CROPS | | | |
| total_damage_usd | property + crop damage | | | |
| duration_hours | END_DATE_TIME - BEGIN_DATE_TIME | | | |
| tor_ef_scale | TOR_F_SCALE (tornadoes only) | | | |
| source | SOURCE (who reported the event) | | | |
| begin_lat | BEGIN_LAT (missing for zone-based events) | | | |
| begin_lon | BEGIN_LON | | | |
