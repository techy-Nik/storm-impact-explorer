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
Written once the app is final. Covers: uploading a file, the metric switch, the year slider,
clicking a state on the map, the hazard clock (custom D3 component), and the scatter.

## 3. Insights and limitations (Sahaj, ~2 min)
- Heat kills the most people (4,011 deaths) but does little damage; hurricanes and floods destroy the most property.
- Damage is spiky: a few hurricane and flood years dominate the total.
- Every hazard has a season (tornadoes in spring, heat in July, hurricanes in September).
- What a director does with this: budget by hazard, staff by month, focus on the states that keep appearing.
- Limitations: NOAA damage numbers are estimates, missing damage counted as $0, the $25K threshold,
  and events reported by forecast zone have no coordinates.

## Recording tips
- 1080p, close other tabs, turn notifications off.
- Open the app 2-3 minutes before recording (the free host sleeps and the first load is slow).
- Keep a backup: if the app is down, use the screenshots in `docs/screenshots/`.
