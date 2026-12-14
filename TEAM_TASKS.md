# Team tasks — final submission (Milestone 2)

**Due:** Mon Dec 15, 2026. **Team target:** everything finished on **Sun Dec 14**.
**Submit:** report PDF, live app URL, GitHub link, one contribution statement per member, and the recorded video
(the video replaces the live presentation).

Equal contribution is judged from the contribution statements **and this repo's commit history**,
so everyone commits their own work from their own GitHub account. Never commit for someone else.

| Member | Owns | Files |
|---|---|---|
| **Ashvin Sharma** | Report: Abstract, Introduction, Dataset (What), User (Why) · data dictionary · video segment 1 | `report/sections/00_abstract.tex`, `01_intro.tex`, `02_dataset.tex`, `03_user.tex`, `data/DATA_DICTIONARY.md` |
| **Nikunj Kantaria** | Data pipeline, Tableau draft, Dash app + custom D3 component, hosting · Report: Charts (How) · video segment 2 (demo) + joining the final video | `app.py`, `storm_data.py`, `components/`, `storm_clock/`, `scripts/`, `tableau/`, `report/sections/04_charts.tex` |
| **Sahaj Singh** | Report: Use Case, Conclusion, references, final PDF (5-page limit; figures 1-4 are already in `report/figures/`) · backup screenshots · video segment 3 | `report/sections/05_usecase.tex`, `06_conclusion.tex`, `report/references.bib`, `docs/screenshots/`, `video/` |
| **Everyone** | Your own contribution statement · test the live app once · read `docs/HOW_IT_WORKS.md` so you can explain any part | `CONTRIBUTIONS.md` (your own paragraph only) |

## Timeline
- **Sat Dec 13:** repo and tasks set up; Dash app built and pushed (Nikunj). Ashvin and Sahaj start their report sections.
- **Sun Dec 14, morning:** app live on Render; everyone tests it with an upload and opens issues for bugs.
- **Sun Dec 14, afternoon:** all report sections committed; each member records their video segment.
- **Sun Dec 14, night:** Sahaj compiles the final PDF; Nikunj joins the full video; everyone commits their contribution statement.
- **Mon Dec 15:** submit (spare day for fixes). Open the app link in a fresh browser first — the free tier sleeps.

## Video (6-8 min, every member speaks)
Script and timing are in `video/SCRIPT.md`.
1. Problem and user, about 1.5 min (Ashvin)
2. Live demo of the app, about 3.5 min (Nikunj)
3. Key insights, decision support and limitations, about 2 min (Sahaj)

Everyone sends their clip to Nikunj, who joins them into the final video.

## Delivering the video
- Use `video/title_slide.png` as the opening frame.
- Don't commit video files to GitHub (it rejects files over 100 MB, and the repo should stay small).
  Upload the final video to Google Drive or YouTube (unlisted), then put the link in the README.
  Submit the video wherever the course asks.

## How to commit (pick one)
- **Browser, no setup:** open the file on GitHub, click the pencil icon, edit, then "Commit changes".
- **Git:** `git clone https://github.com/techy-Nik/storm-impact-explorer.git`, edit, then
  `git add <files>`, `git commit -m "Report: dataset section"`, `git pull --rebase`, `git push`.

Each task is also a GitHub issue labeled with the owner's name; close it when it's done.
The report compiles on Overleaf: New Project > Upload Project > upload the `report/` folder as a zip, then Recompile.
