# Final Project — Requirements Checklist

Team: Ashvin Sharma, Nikunj Kantaria, Sahaj Singh
Source: `Project Details and Requirements.docx`. Final submission due **Mon Dec 15, 2026** (team target: Sun Dec 14).
Who owns what: `TEAM_TASKS.md` and the GitHub issues.

Legend: [x] done · [ ] to do (owner)

## Milestone 1 — Tableau draft (done)
- [x] Published: https://public.tableau.com/app/profile/nikunj.kantaria/viz/StormImpactExplorerDraft/StormImpactExplorerDraft

## Final submission: report PDF + live app URL + GitHub link + contribution statements + recorded video

### 1. Dataset (What)
- [x] NOAA NCEI Storm Events Database (on Data.gov), public domain.
- [x] 21 columns, 37,987 rows. Categorical columns include state, region, season, event_type, hazard_group
      and source; quantitative columns include deaths, injuries, the damage columns and duration.
- [x] Cleaning recorded (`python scripts/clean_data.py` prints every number).
- [ ] `data/DATA_DICTIONARY.md` and the report's attribute table (Ashvin).
- [ ] Report: source + license, cleaning steps, domain paragraph, questions paragraph (Ashvin).

### 2. User (Why)
- [x] Audience: state emergency-management directors.
- [ ] Report: decisions, why a visualization beats a table, 3-4 abstract tasks, validation paragraph (Ashvin).

### 3. Charts (How)
- [x] Four interactive charts with data-driven takeaway titles: map, stacked bars, scatter, hazard clock.
- [x] The custom chart is a real Dash component written in React + D3 (`components/hazard_clock`).
- [x] Every chart has a tooltip and is clickable. Controls: upload, metric, years, clock scale.
      Clicks in any chart filter the others.
- [x] Report: Charts section, controls, and what changed since Tableau (`04_charts.tex`).
- [x] Figures 1-4 in `report/figures/`.

### 4. Web application
- [x] Upload works for the cleaned CSV and raw NOAA files; every chart is built from the uploaded file.
- [x] Live: https://storm-impact-explorer.onrender.com (free Render plan; it sleeps, so open it a minute early).
- [x] GitHub repo with README (description + how to run locally), requirements.txt, and the dataset.
- [x] App URL on report page 1 (`report/main.tex`).

### 5. Report (3-5 pages, IEEE conference template, double column)
- [x] Page 1: title, names, app URL, GitHub URL. [ ] Abstract (Ashvin).
- [ ] Introduction, Dataset, User (Ashvin) · [x] Charts (Nikunj) · [ ] Use Case, Conclusion (Sahaj).
- [ ] References checked, PDF compiled on Overleaf, within 5 pages (Sahaj).
- [ ] Every figure referenced in the text. The Charts section cites Figs. 1-4; the Use Case should too.

### 6. Video (replaces the live presentation, 6-8 min)
- [x] Script and timing in `video/SCRIPT.md`; title slide `video/title_slide.png`.
- [ ] Segment 1 (Ashvin) · Segment 2, demo (Nikunj) · Segment 3 (Sahaj) · joining the parts (Nikunj).
- [ ] Final video uploaded (Drive or YouTube, unlisted) and linked in the README; not committed to Git.
- [ ] Backup screenshots in `docs/screenshots/` (Sahaj).

### 7. Policies
- [ ] Each member commits their own work from their own GitHub account. Contribution is judged from the history.
- [ ] Each member writes their own paragraph in `CONTRIBUTIONS.md`.
- [ ] Everyone reads `docs/HOW_IT_WORKS.md`; every member must be able to explain all of the work.
