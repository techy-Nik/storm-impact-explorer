# How the app works (read this before the video)

Every member should be able to explain any part of the project. This page covers all of it in plain words.

## 1. Data: from NOAA files to one clean table
- `scripts/download_raw.py` downloads NOAA's yearly "details" files for 2016-2025 (one row per storm event, 51 columns).
- `storm_data.py` → `clean_raw_noaa()` cleans them:
  1. Keeps only the 50 states and DC (drops marine zones, lakes and territories).
  2. Turns damage text like `25.00K` or `1.5M` into dollars (`parse_damage`).
  3. Adds direct and indirect deaths and injuries.
  4. Parses the dates and works out the duration in hours.
  5. Keeps "significant" events only: at least $25,000 of damage, or at least one death or injury.
  6. Maps about 55 NOAA event types to 9 hazard groups (`HAZARD_GROUPS`). Each group needs a
     different kind of response: Flood, Heat & Drought, Tropical & Coastal, Hail, Tornado,
     Thunderstorm & Wind, Winter & Cold, Wildfire, Other.
  7. Adds the Census region and the season.
- Result: `data/storm_events_2016_2025.csv`, 37,987 rows by 21 columns.

## 2. Upload (requirement: charts come from the uploaded file)
- The `dcc.Upload` box takes one or more files and sends them to the server as base64 text.
- `storm_data.load_upload()` decodes them (it also unzips `.gz`) and checks which kind of file it is:
  - **Raw NOAA file** (has `STATE, EVENT_TYPE, BEGIN_DATE_TIME, DAMAGE_PROPERTY, EVENT_ID`): it's cleaned
    with the same steps as above.
  - **Cleaned file** (has `year, month, state, event_type, deaths, injuries, total_damage_usd`): it's used as is.
  - **Anything else:** the app shows an error saying which columns are missing.
- The cleaned table stays **on the server** (in memory, plus a pickle file in the temp folder). The browser only
  holds a short key in `dcc.Store(id="dataset")`, so callbacks stay fast.
- Every chart callback starts with `get_df(dataset_key)`, which is why every chart is built from the uploaded file.

## 3. Controls and the shared selection (interactions)
| Control | Type | User question it answers |
|---|---|---|
| Impact metric (Damage / Deaths / Injuries / Events) | Dash callback input | "Does the picture change if I care about lives instead of dollars?" |
| Years range slider | Dash callback input | "What happened in the last 3 years, or in one specific year?" |
| Clock scale (Seasonal shape / Absolute) | Dash callback input | "When does *each* hazard peak?" vs. "When is the *overall* worst time of year?" |
| Click a state on the map | cross-filter | "What hits *my* state, and when?" |
| Click a bar segment, a scatter dot or a hazard button | cross-filter | "Show me just this hazard everywhere." |
| Click a clock cell, ring name or month | cross-filter | "Which states suffer floods in July?" |
| Hover any mark | tooltip | Exact numbers for that mark. |

How the linking works: one callback (`update_selection`) listens to clicks from every chart and keeps
`{state, hazard, month}` in `dcc.Store(id="selection")`. Every chart callback takes that store as an input
and filters the data with `view()`. A chart doesn't filter on its *own* dimension; it highlights it instead.
For example, the map isn't filtered by state, it outlines the selected one, so you can still click a different state.
Clicking the same thing again clears it; so do the chips and "Reset all".

## 4. The four charts (What / Why / How)
1. **State map (Plotly choropleth).**
   - Mark: area (each state).
   - Channel: color luminance from one blue hue (light = little, dark = a lot) on a **log scale**,
     because damage spans five orders of magnitude.
   - Answers *where*.
   - Rejected alternative: a bar chart of 51 states. It's exact, but it hides the geographic clusters
     (Gulf Coast, Southwest heat).
2. **Yearly trend (Plotly stacked bars).**
   - Marks: bars. Channels: position on a common scale (year, value), and color hue for the hazard group
     (identity, in a fixed order with fixed colors).
   - Answers *how impact changes over years and which hazards cause the spikes*.
   - Rejected alternative: a line chart per hazard. Nine crossing lines are hard to read, and the total is lost.
3. **Kill vs. destroy (Plotly scatter, log-log).**
   - Marks: points, one per NOAA event type. Channels: horizontal position = damage,
     vertical position = deaths, area = number of events, hue = hazard group.
   - Relationship between two quantitative attributes. Heat sits top-left (kills, little damage);
     hurricanes and floods sit right (destroy).
   - Zeros can't sit on a log scale, so they're drawn on the axis floor, labeled "$0" and "0".
   - Direct labels only on the extremes.
   - Rejected alternative: two separate bar charts. They can't show the trade-off between the two attributes.
4. **Hazard clock (custom React + D3 Dash component).**
   - Marks: arc cells; months clockwise (angle), one ring per hazard (radius).
   - Channel: luminance of one blue hue = the share of that hazard's year (or the absolute amount).
   - Answers *when each hazard peaks*. It's circular because the calendar wraps: December sits next to January.
   - Rejected alternative: the rectangular heatmap from the Tableau draft, where December and January are
     at opposite ends.

Colors: the 9 hazard hues come from a validated categorical palette, always in the same order, so a hazard
has the same color in every chart. "Other" is gray. Text always uses dark/gray ink, never the series color.
The table under the charts is the accessible "table view" of the numbers.

## 5. How the custom component was built
- Source: `components/hazard_clock/src/lib/components/HazardClock.react.js`, a React class component.
  React owns the `<svg>` element; D3 draws inside it in `draw()`, called after every render
  (`componentDidMount` / `componentDidUpdate`).
- D3 modules used:
  - `d3-shape` `arc()`: the ring cells.
  - `d3-scale` `scaleSequential`: the color scale.
  - `d3-interpolate`: the blue ramp.
  - `d3-selection`: data join and events.
  - `d3-format`: numbers.
- Clicking calls `setProps({clickData: {hazard, month, ts}})`. That's how a JS component talks back to
  Dash: `clickData` becomes a normal callback input in Python.
- Build (`npm run build` in `components/hazard_clock`):
  1. **webpack + Babel** bundle the JSX and D3 into `storm_clock.min.js`
     (React itself isn't bundled; Dash provides it).
  2. **`dash.development.component_generator`** reads the `propTypes` with react-docgen and generates
     the Python class `storm_clock/HazardClock.py`.
  3. `copy_package.js` copies the package to the repo root.
- `storm_clock/__init__.py` tells Dash to serve the JS bundle. The app then uses it like any component:
  `HazardClock(id="clock", data=..., scale="share")`.

## 6. Hosting
- The `Dockerfile` installs `requirements.txt` and runs the app with gunicorn (a production web server).
- `render.yaml` tells Render to build that Dockerfile as a free web service. Every push to `main` redeploys it.
- The free plan sleeps after 15 minutes without visitors, and the next visit takes about a minute to wake it.
  Uploaded files are lost when it sleeps; that's fine, because the bundled dataset always loads.
- `scripts/deploy_hf.py` can deploy the same container to Hugging Face Spaces instead, but Hugging Face now
  requires a paid PRO plan for Docker Spaces.
