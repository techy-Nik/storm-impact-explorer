# Video script (6-8 minutes, every member speaks)

The recorded video replaces the live presentation. Each member records their own segment
(screen + voice, e.g. OBS, Zoom, or the Windows Snipping Tool screen recorder), then Sahaj joins them
into one file. Target about 7 minutes, so there's room on both sides of the 6-8 minute limit.

| # | Segment | Speaker | Time | Show on screen |
|---|---|---|---|---|
| 1 | Problem and user | Ashvin | 0:00-1:30 | Title slide, then the app's header |
| 2 | Live demo | Nikunj | 1:30-5:00 | The live app (upload, each chart, cross-filtering) |
| 3 | Key insights, decision support, limitations | Sahaj | 5:00-7:00 | The app with filters already set |

## 1. Problem and user (Ashvin, ~1.5 min)
- Who: state emergency-management directors. Their decisions: where to pre-position crews and
  supplies, which hazards get preparedness money, and which months to staff up.
- The data: NOAA Storm Events Database 2016-2025, 37,987 significant events
  ($235.1B damage, 9,787 deaths, 19,119 injuries).
- Why a visualization: a 38,000-row table can't show where, when and which hazard at a glance.
- The four questions the app answers (one per chart).

## 2. Live demo (Nikunj, ~3.5 min)
Live app: https://storm-impact-explorer.onrender.com (open it 2 minutes early; the free host sleeps).
What to say is in quotes; what to do is in brackets.

1. **Overview (20 s).** [Page at the top.] "This is the Storm Impact Explorer, live on Render. The top row
   says 37,987 significant storms caused $235.1B of damage, 9,787 deaths and 19,119 injuries from 2016 to 2025."
2. **Upload (40 s).** [Click "Download it", then drag the file into the upload box.] "Every chart is built
   from the uploaded file. It takes our cleaned CSV or raw NOAA files." [Optional: upload the raw
   `StormEvents_details...d2024...csv.gz`; it takes about 15 s, so cut the wait in editing. The whole
   page becomes 2024 only. Then click "Use the bundled 2016-2025 data".]
3. **Map + metric switch (40 s).** [Hover Texas.] "With damage, Texas is #1 with $68.4B, 29% of the total."
   [Click "Deaths".] "Switch to deaths and the story changes: Arizona is #1 with 2,824 deaths. Every title
   rewrites itself from the data."
4. **Cross-filtering (40 s).** [Click Arizona on the map.] "Clicking a state filters everything else. In
   Arizona, Excessive Heat kills the most, 1,497 deaths, and the clock shows heat peaking in July. So an
   Arizona director staffs up for heat in summer."
5. **Trend + scatter (30 s).** [Reset all, click "Damage".] "Damage has no steady baseline. It spikes in
   hurricane and flood years, and 2017 was $63.2B, 3.3 times the median year." [Point at the scatter.]
   "Heat sits top-left: it kills without destroying. Hurricanes sit far right: they destroy property."
6. **Hazard clock, our custom D3 component (40 s).** [Hover a few cells, then click the "Tropical" ring
   label.] "This chart is our own React and D3 Dash component. Months go around the circle so December
   sits next to January, and each ring is a hazard. Tropical storms peak in August, 37% of their yearly
   damage." [Click "Absolute amount".] "Absolute mode shows which hazard is biggest in each month."
7. **Years slider + table (20 s).** [Drag the slider to 2023-2025.] "For the last three years Florida
   leads with $8.1B." [Scroll down.] "The table lists the individual events behind every view."

## 3. Insights and limitations (Sahaj, ~2 min)
- Heat kills the most people (4,011 deaths) but does little damage; hurricanes and floods destroy the most property.
- Damage is spiky: a few hurricane and flood years dominate the total.
- Every hazard has a season: tornadoes are most frequent in April, heat in July, and tropical storms are most
  frequent and deadliest in September, although August has the most tropical damage (Harvey, Ida).
- What a director does with this: budget by hazard, staff by month, focus on the states that keep appearing.
- Limitations: NOAA damage numbers are estimates, missing damage counted as $0, the $25K threshold,
  and events reported by forecast zone have no coordinates.

## Recording tips
- 1080p, close other tabs, turn notifications off.
- Open the app 2-3 minutes before recording (the free host sleeps and the first load is slow).
- Keep a backup: if the app is down, use the screenshots in `docs/screenshots/`.
