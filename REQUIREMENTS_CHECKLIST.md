# Final Project — Requirements Checklist

Team: Ashvin Sharma, Nikunj Kantaria, Sahaj Singh
Source: `Project Details and Requirements.docx` (re-read in full 2026-11-21)

Legend: [x] done · [~] planned / in progress · [ ] not started · (!) needs the team

## Milestone 1 — Tableau draft (due Sun 2026-11-22 11:59 pm)
- [x] First version of the charts + dashboard in Tableau, published link submitted:
  https://public.tableau.com/app/profile/nikunj.kantaria/viz/StormImpactExplorerDraft/StormImpactExplorerDraft
- (!) Delete the older duplicate "Storm_Impact_Draft" from the Tableau Public profile.

## Final submission: report PDF + live app URL + GitHub link + contribution statement per member

### 1. Dataset (What)
- [x] Open, reputable source: NOAA NCEI Storm Events Database (listed on Data.gov), public domain.
- [x] >= 12 columns (21) and >= 1,000 rows (37,987).
- [x] >= 4 categorical (state, region, season, event_type, hazard_group, source, county_zone)
      and >= 4 numerical (deaths, injuries, property/crop/total damage, duration_hours, lat/lon).
- [x] Cleaning steps recorded (`scripts/clean_data.py` prints the numbers).
- [ ] Report: cite source + license, cleaning steps, attribute table (attribute | type | key/value),
      one paragraph on domain relevance, one on the questions the data answers.

### 2. User (Why)
- [x] Specific audience: state emergency-management directors.
- [ ] Report: their decisions, the data that supports them, why a visualization beats a table.
- [ ] Report: 3-4 tasks in course vocabulary (action + target + attributes).
- [ ] Report: validation paragraph.

### 3. Charts (How)
- [~] Four interactive charts, each answering a distinct question with a takeaway title:
      state map (geographic), yearly trend by hazard (change over time),
      kill-vs-destroy scatter (relationship of two quantitative attributes),
      custom React + D3 "hazard clock" (seasonal distribution).
- [~] At least 2 chart types (map, bars, scatter, radial heatmap).
- [~] Custom chart is a real Dash custom component (JS/React + D3), not a Plotly chart.
- [~] Every chart has an interaction; >= 2 callback-driven controls; a click in one chart updates others.
- [ ] Report: one paragraph per chart (marks, channels, why they fit, one rejected alternative;
      for the custom chart, how it was built); one sentence per control naming the user question.
- [ ] Report: one paragraph on what changed since the Tableau draft (notes in `tableau/MILESTONE1.md`).

### 4. Web application
- [~] Dash app with file upload; every chart generated from the uploaded file (cleaned CSV or raw NOAA file).
- [~] App tells the visual narrative (story text, takeaway titles).
- [ ] Hosted publicly (Hugging Face Spaces) and kept live until grades are posted.
      Free tiers sleep, so open the link shortly before submitting/presenting.
- [ ] GitHub repo: README (description + how to run locally), requirements.txt, the dataset.
- [ ] App URL on report page 1 and in the presentation.

### 5. Report (3-5 pages incl. references, official IEEE conference template, double column)
- [ ] Page 1: title, member names, app URL, GitHub URL, 3-5 sentence abstract.
- [ ] Introduction, Dataset (What), User (Why), Charts (How), Use Case, Conclusion.
- [ ] Every figure numbered, captioned, and referenced in the text.

### 6. Presentation (6-8 min, live in class)
- [ ] Problem & user (1 min), live demo (3-4 min), key insights (1-2 min), decision support + limitations (1 min).
- (!) Every member speaks.
- [ ] Backup screenshots / short screen recording in case the network or app fails.

### 7. Policies — need the whole team
- (!) **Equal contribution shows in the GitHub history.** Add Ashvin and Sahaj as collaborators,
      and have each of them commit their own parts (e.g. report sections, README, slides, data notes).
      Commits must come from each person's own account; nobody should commit under someone else's name.
- (!) Contribution statement for each member (short, honest, matches the commits).
- (!) AI use is allowed, but every member must be able to explain all of the work in the
      presentation. Each member should read the code and the "how it works" notes before presenting.

## Open questions for the team
- Final submission due date and presentation date?
- Who presents which segment, and who owns which report sections?
