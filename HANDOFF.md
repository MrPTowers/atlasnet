# Handoff: where ATLAS (socialist edition) stands

Written 2026-12-24, last updated 2026-12-26, so that a new chat can go on without the old one. `CLAUDE.md` holds the lasting rules; this file only the current state. Update it, or empty it, when it is out of date.

## Paused: ATLAS - Borikén, step 1 (2026-12-26)

The Puerto Rico page ([issue 21](https://github.com/MrPTowers/atlasnet/issues/21)); decisions in `pipelines/boriken/DECISIONS.md`. Page in `boriken/` (index.html, app.js, data/, img/), pipeline in `pipelines/boriken/`: elections.py, status.py and offices.py (read `raw/boriken/elec/`, git-ignored) -> out/, map.py (Census shapes, relief), changes.json (who took office since the 2024 election), build.py, texts.py (all texts in both languages with sources; `--check` looks for every quote on its page).

- Done: data for 19 governor votes and 7 status votes by municipality (every column adds up to the printed total, 2024 equals the official file), mayors, legislature, map, page, texts and commentary drafts; every quoted passage was found on its page.
- Not done: run `tests/test_boriken.py` for the first time (`-k data`, `-k desktop`, `-k phone`), look at the page with its texts on desktop and phone, reread the commentary, create the artifact (not published yet), add the project to CLAUDE.md, comment on issue 21.
- To check: facts/P7.json (governors, parties) is not used yet; the president's full list of board members has no verified source; changing the year is one repaint of about 50 ms in the software renderer (tests/perf_boriken.py, needs `python3 -m http.server 8766 --directory boriken`).
- After that: steps 2 to 4, and ask MrPTowers before creating the nightly news run.

## State

- `main` is complete: nothing is uncommitted and no work is half done. ATLAS - Red has the same data and page as `main`.
- The four scheduled tasks run on their own (`CLAUDE.md`, "Scheduled tasks"). The economy task was tested in the cloud on 2026-12-24: it pushed and updated the live page by itself.
- The pull request with the election calendar (UriFuentes/atlasnet, number 27) was merged by Uriel on 2026-12-24. Its branch `election-calendar` on this repo is no longer needed; deleting it is MrPTowers' call.

## Coming up

| When (Puerto Rico) | What | To do |
| --- | --- | --- |
| Monday 2026-12-28, 9:00 AM | first weekly conflicts check | review its pull request with MrPTowers; only they decide on merging. Check that it has no credit line |
| Friday 2027-01-01, 9:00 AM | first monthly politics and calendar run | never run in the cloud before: read its log, commit and issue |
| Friday 2027-01-15, 9:00 AM | monthly economy run, now with ship traffic | look at its report |

The politics run lists commentary texts that no longer fit the government in office. They are rewritten in a chat with MrPTowers, by `pipelines/commentary/POSITIONS.md`.

Next work in a chat, already agreed:

- **Commentary for Economic blocs**: the mode is live with an empty slot. Agree the positions with MrPTowers first, then write the texts (kind `orgs`, keyed by organisation id, plus `overview`).
- **A separate page about Puerto Rico only** ([issue 21](https://github.com/MrPTowers/atlasnet/issues/21)): in the backlog, not started.

## Offered, not decided

Ask MrPTowers before starting any of these:

- A scheduled refresh for the policy rates that aren't from the BIS.
- Deleting the first-generation policy-rate files (`pipelines/economy/make_rate_jobs.py`, `RATES.md`, `unions_to_extra.py`).
- A refresh for Sanctions and UN votes (#20): the UN Library's newest file names have to be read in a browser.
- Data gaps, each listed in its issue: #4, #5, #9, #10, #13, #14, #15, #16, #17, #20.

## Small things to know

- Doubtful votes, old values kept: the date of the next parliamentary votes in Montenegro (30 June or 12 July 2027) and Angola (24 or 31 August 2027 at the latest); the days Brazil's and Bulgaria's 2026 presidential results were certified (official sites didn't open).
- Malaysia's cabinet is unsettled since Barisan Nasional left the government on 21 December 2026: the ministers shown are from before; check foreign affairs, defence and environment.
- Mongolia's finance and interior ministers rest on the press and Wikipedia: no official page naming them opened.
- Suriname's and Liberia's 2025 exports more than doubled in UN Comtrade; not checked against another source.
