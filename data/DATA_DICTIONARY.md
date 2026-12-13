# Data dictionary — data/storm_events_2016_2025.csv

37,987 rows by 21 columns. Each row is one significant storm event in the 50 states or DC, 2016-2025.

- **Type:** categorical, ordinal or quantitative. Spatial and temporal attributes are marked in brackets.
- **Key or value:** a key identifies a row or a group that the charts summarize; a value is measured or
  recorded for the event. `event_id` is the only key that is unique for every row.

The attribute table in the report (`report/sections/02_dataset.tex`) is a short version of this one.

"From NOAA column" shows where each column comes from (see `clean_raw_noaa()` in `storm_data.py`).
NOAA's official meaning of every raw column is in the Storm Data bulk CSV format guide:
https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/Storm-Data-Bulk-csv-Format.pdf

| Attribute | From NOAA column | Type | Key / value | Description |
|---|---|---|---|---|
| event_id | EVENT_ID | Categorical (identifier) | Key (one per row) | NOAA's unique number for the event. |
| begin_date | BEGIN_DATE_TIME (date part) | Ordinal (temporal) | Key | Day the event began, YYYY-MM-DD. |
| year | from BEGIN_DATE_TIME | Ordinal (temporal) | Key | Year the event began, 2016-2025. |
| month | from BEGIN_DATE_TIME | Ordinal (temporal, cyclic) | Key | Month the event began, 1-12. December is followed by January. |
| season | derived from month (Dec-Feb = Winter, ...) | Ordinal (temporal, cyclic) | Key | Meteorological season: Winter, Spring, Summer or Fall. |
| state | STATE | Categorical (spatial) | Key | State name; the 50 states and the District of Columbia. |
| state_abbr | derived from state | Categorical (spatial) | Key | Two-letter state code, used to draw the map. |
| region | derived: U.S. Census region of the state | Categorical (spatial) | Key | Census region: Northeast, Midwest, South or West. |
| county_zone | CZ_NAME | Categorical (spatial) | Key | County or forecast zone where the event was recorded; names repeat across states. |
| event_type | EVENT_TYPE | Categorical | Key | NOAA's event type, e.g. Flash Flood; 40 types appear in the file. |
| hazard_group | derived: our 9 groups of event types (`HAZARD_GROUPS`) | Categorical | Key | One of 9 groups of event types that need a similar response. |
| deaths | DEATHS_DIRECT + DEATHS_INDIRECT | Quantitative | Value | People killed, directly or indirectly. |
| injuries | INJURIES_DIRECT + INJURIES_INDIRECT | Quantitative | Value | People injured, directly or indirectly. |
| property_damage_usd | DAMAGE_PROPERTY ("25.00K" -> 25000) | Quantitative | Value | Estimated property damage in nominal dollars; missing is stored as 0. |
| crop_damage_usd | DAMAGE_CROPS | Quantitative | Value | Estimated crop damage in nominal dollars; missing is stored as 0. |
| total_damage_usd | property + crop damage | Quantitative | Value | Property plus crop damage; the app's default metric. |
| duration_hours | END_DATE_TIME - BEGIN_DATE_TIME | Quantitative | Value | Hours from the start to the end of the event; 0 if both times are the same. |
| tor_ef_scale | TOR_F_SCALE (tornadoes only) | Ordinal | Value | Tornado strength, EF0 (weakest) to EF5; EFU means unknown. Empty for the 32,816 other events. |
| source | SOURCE (who reported the event) | Categorical | Value | Who reported the event, e.g. Emergency Manager or Trained Spotter. |
| begin_lat | BEGIN_LAT (missing for zone-based events) | Quantitative (spatial) | Value | Latitude where the event began, in degrees; empty in 11,366 rows. |
| begin_lon | BEGIN_LON | Quantitative (spatial) | Value | Longitude where the event began, in degrees; empty in the same 11,366 rows. |
