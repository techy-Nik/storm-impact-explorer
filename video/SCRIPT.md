# Video script (6-8 minutes, every member speaks)

The recorded video replaces the live presentation. Each member records their own part (screen + voice,
e.g. the Windows Snipping Tool screen recorder, OBS or Zoom), then Sahaj joins them into one file.
Or record one Zoom/Meet call where each person shares the app and speaks in turn.

| # | Part | Speaker | Time | On screen |
|---|---|---|---|---|
| 1 | Problem, user, data, tasks | Ashvin | 0:00-2:00 | Title slide, then the top of the live app |
| 2 | Live demo + how the custom chart was built | Nikunj | 2:00-5:45 | The live app |
| 3 | Insights, decision support, limitations | Sahaj | 5:45-7:30 | The app with a filter set |

How to read the scripts: plain text is what you say. **[Bold brackets]** are what you do on screen.
Speak at a normal, relaxed pace; the word counts are set for about 140 words a minute.
Every number below was checked against the data and the live app.

## 1. Problem, user, data, tasks (Ashvin, ~2 min, about 270 words)

**[Show `video/title_slide.png`.]**

Hi, we are Ashvin Sharma, Nikunj Kantaria and Sahaj Singh, and this is our project, Storm Impact Explorer.

Every year, storms in the United States kill about a thousand people and cause more than 20 billion dollars of
damage. Our user is a state emergency-management director. Before each season, a director has to make three
decisions: where to place crews and supplies, which hazards get preparedness money, and which months need
extra staff.

**[Switch to the live app, top of the page.]**

For our data, we used the NOAA Storm Events Database. It is public domain U.S. government data. We downloaded
ten years, 2016 to 2025: 655,087 rows and 51 columns. We cleaned it in Python. We kept only the 50 states and
DC. We turned damage text like "25K" into dollars. We added direct and indirect deaths and injuries. And we
kept only significant events, meaning at least 25,000 dollars of damage, or at least one death or injury. We
also grouped NOAA's event types into nine hazard groups, like Flood, Tornado and Heat, because each group
needs a different kind of response. The final dataset has 37,987 events and 21 columns. It has categorical
attributes, such as state, hazard group and event type, and quantitative attributes, such as deaths,
injuries and damage.

A table with almost 38,000 rows can't show patterns, so we turned the director's questions into four tasks.
One: compare states and find the hardest hit. Two: discover how the impact changes over the years. Three:
explore which hazards kill people and which destroy property. And four: identify the month when each hazard
peaks. Each task gets its own chart. Now Nikunj will show you the app.

## 2. Live demo and the custom chart (Nikunj, ~3.75 min, about 520 words)

Before recording: open https://storm-impact-explorer.onrender.com two minutes early (the free host sleeps),
and download `data/samples/raw_noaa_2025_gulf_states.csv.gz` from GitHub so it's ready to drag in.

**[Top of the page. Point at the four number tiles.]**

Thanks, Ashvin. This is our app, live on the web. The top row shows totals for whatever is on screen: 37,987
events, 235.1 billion dollars of damage, 9,787 deaths and 19,119 injuries. The sentence under it sums up the
current view.

**[Drag `raw_noaa_2025_gulf_states.csv.gz` onto the Data file box.]**

Every chart is built from the uploaded file, not hard-coded. This is a raw NOAA file for five Gulf states in
2025. The app sees that it is raw and cleans it with the same steps Ashvin described: 11,762 rows become 650
significant events. The map now shows only those states, and the year slider is 2025. The app also accepts
our cleaned CSV, and a wrong file gets an error message.

**[Click "Use the bundled 2016-2025 data".]**

Now back to the full data. The first chart, the map, answers "where". Each state is a mark, and its shade
shows the selected metric: darker means more. We used a log scale, because state damage goes from about 4
million to 68 billion dollars.

**[Hover Texas.]**

Texas is first, with 68.4 billion, 29 percent of the total.

**[Click "Deaths".]**

But with deaths, Arizona is first, with 2,824. Every title is written by the code from the data, so it
updates with every change.

**[Click Arizona on the map.]**

Clicking a state filters all the other charts. In Arizona, the scatter shows Excessive Heat kills the most,
1,497 deaths, and the clock shows heat peaking in July. So an Arizona director should staff up for heat in
summer.

**[Click "Reset all", then click "Damage".]**

The second chart, the stacked bars, answers "when, across the years". Bar height is the total for each year,
and color is the hazard group. Each hazard keeps the same color in every chart. Damage has no steady baseline:
2017 was 63.2 billion, 3.3 times a normal year, led by floods from Hurricane Harvey.

**[Click a blue Flood segment. Then click it again to clear.]**

Clicking a segment focuses every chart on that hazard.

**[Point at the scatter.]**

The third chart, the scatter, shows how two numbers relate. Each dot is a NOAA event type. Across is damage,
up is deaths, both on log scales, and dot size is the number of events. Heat sits at the top left: it kills,
but destroys little. Hurricanes sit far right: they destroy the most, 70.1 billion dollars.

**[Point at the hazard clock. Hover a few cells.]**

The fourth chart is the hazard clock, our custom chart. It isn't Plotly: we built it ourselves in React and
D3. Months go clockwise, each ring is a hazard, and the shade is that month's share of the hazard's year. A
circle fits because the calendar wraps around: December sits next to January.

**[Click the "Tropical" ring label.]**

Tropical storms peak in August, with 37 percent of their yearly damage. Inside the component, D3 draws each
cell as an arc. When I click, the component sends the click back to Dash, and a Python callback filters the
other charts. We bundled it with webpack and generated its Python class with Dash's component tools.

**[Click "Absolute amount", then "Reset all".]**

This switch shows absolute amounts instead of shares.

**[Drag the year slider to 2023-2025.]**

The year slider limits every chart. In the last three years, Florida leads, with 8.1 billion.

**[Scroll down to the table.]**

And this table lists the individual events behind the current view. Now Sahaj will explain what this means
for a director.

## 3. Insights, decision support, limitations (Sahaj, ~1.75 min, about 255 words)

Before recording: open the app, press F5, click **"Deaths"** and then the **"Heat & Drought"** button in the
hazard row, so all charts show heat deaths.

**[Charts showing heat deaths.]**

Thanks, Nikunj. So what does this mean for a director? First, the deadliest hazard is not the costliest. Heat
and drought cause 41 percent of all storm deaths, 4,011 people, but less than 1 percent of the damage. Tropical
storms and floods are the opposite: together they cause 71 percent of the damage. A budget based only on
damage would underfund heat.

**[Click "Damage", click "Heat & Drought" again to clear it, and point at the bar chart.]**

Second, damage comes in spikes. 2017 and 2018 alone hold 44 percent of the decade's damage. So a director
should keep reserves for a bad year, not an average one.

**[Scroll down to the hazard clock.]**

Third, every hazard has a season. Tornadoes are most frequent in April, heat in July, and tropical storms in
September, while August brings the most tropical damage. That tells a director which months to staff up, and
when to move crews and supplies before the season starts.

**[Scroll up, click "Deaths", then click Arizona on the map.]**

And every state is different. In Arizona, 96 percent of storm deaths come from heat, so that state's plan
should start with heat.

Our app also has limits. NOAA's damage numbers are estimates, not adjusted for inflation, and missing damage
counts as zero, so the totals are probably low. Events under 25,000 dollars with no casualties are left out.
About 11,000 events have no exact location, so the app works at the state level. And it shows the past; it
cannot forecast the next storm.

**[Click "Reset all".]**

In short, Storm Impact Explorer shows a director where, when and which storms hurt their state, so they can
plan for them. Thank you for watching.

## Joining the video (Sahaj)
1. Collect `Ashvin_part1.mp4`, `Nikunj_part2.mp4` and your own `Sahaj_part3.mp4` (shared Google Drive folder).
2. Open **Clipchamp** (free with Windows) > Create a new video > import the three clips and
   `video/title_slide.png`.
3. Drag them onto the timeline in order. Put the title slide first for about 5 seconds, unless Ashvin
   already shows it in his clip.
4. Trim dead air at the start and end of each clip, and any mistakes.
5. Check the total length is **6-8 minutes**, then Export at **1080p**.
6. Upload to Google Drive (share: anyone with the link can view) or YouTube (unlisted).
7. Add the link to the README (Live app section) from your GitHub account, and send it to Nikunj for the submission.

## Recording tips
- 1080p, close other tabs, turn notifications off.
- Open the app 2-3 minutes before recording (the free host sleeps and the first load is slow).
- Keep a backup: if the app is down, use the screenshots in `docs/screenshots/`.
