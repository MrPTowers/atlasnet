# Handoff: where ATLAS (socialist edition) stands

Written 2026-12-24, last updated 2026-12-26, so that a new chat can go on without the old one. `CLAUDE.md` holds the lasting rules; this file only the current state. Update it, or empty it, when it is out of date.

## ATLAS - Borikén: steps 1, 2 and 3 done (2026-12-26)

The Puerto Rico page ([issue 21](https://github.com/MrPTowers/atlasnet/issues/21)), a private artifact since 2026-12-26; `CLAUDE.md`, "ATLAS - Borikén", says how it is built. Step 1 = elections for governor, status votes, mayors, legislature, "Who really decides", with texts and commentary in Spanish and English.

- The commentary was reviewed with MrPTowers on 2026-12-26; the agreed line is in `pipelines/boriken/DECISIONS.md`.
- Step 2 = "Economía" (15 measures by municipality) and "Junta y deuda" (charts, timeline). Its four commentary blocks (econ, tax, debt, light) were reviewed with MrPTowers on 2026-12-26 (positions in DECISIONS.md).
- Step 2 gaps: no outages by municipality (LUMA files districts only); no residence of Law 22 investors by municipality; exempted taxes only for the ten largest municipalities; no debt figures year by year (GAO charts only; the budget portal and gao.gov refuse automated requests); no population series before 1920 (the 1899 and 1910 figures found don't add up to the island).
- Watch: LUMA's request for reconsideration (filed 2026-12-07) after the Supreme Court voided its contract extension on 2026-11-25; PREPA's debt plan. Both stand in econ_texts.py (TIMELINE, CMT light).
- Step 3 = "Tierra y bases" (bases, Vieques and Culebra, contamination, wars; farms, coast, protected land). Its five commentary blocks (mil, vieques, toxic, wars, land) were reviewed with MrPTowers on 2026-12-26 (positions in DECISIONS.md).
- Step 3 gaps: the list of bases is not complete (no usable source for Fort Brooke, Henry Barracks, Tortuguero, Sabana Seca's dates, Isla Grande); PFAS at the bases (the Army's pages refuse scripts); cancer by municipality; dead in Iraq and Afghanistan; JROTC and enlistment figures; the share of land the military once held; farm counts 1910-2012; imported food rests on one 2020 study; no recent source for Playas pa'l Pueblo, Sol y Playa (2023), Isabela Reefs (2025) and Playuela (2017). The page of the Centro de Periodismo Investigativo on the seed companies is behind a browser check, so its passage can only be checked by hand.
- Watch: the forces at Roosevelt Roads and any new use of Vieques; Esencia (location approved in July 2026, residents weigh a lawsuit, Law 82 of 2026 asks a bond); PC 25 on the shoreline; automatic draft registration (announced for December 2026, not confirmed as begun); AES. All in land_texts.py.
- Step 4 (labour and daily news) was paused on 2026-12-26, half done, on the branch `boriken-step4`. Nothing of it is on `main` or on the live page. See the next section.
- Gaps: no verified full list of board members; no registered-voter figure for 1967; the campaign and aftermath of the 1993 vote; the names of the write-in candidates. `facts/P7.json` (list of governors, parties) is not used yet.
- Changing the year is one repaint of about 50 ms on a desktop and 220 ms on a 4x slowed phone, without a graphics card; not yet tried on a real phone.

## ATLAS - Borikén: step 4, paused (branch `boriken-step4`)

Decisions: `pipelines/boriken/DECISIONS.md` on that branch, "Step 4". Both tabs ("Noticias", first and open at the start; "Trabajo") go live together.

- **Done, never opened in a browser:** the code of both tabs in `boriken/app.js`; jobs and pay (`work.py`), union votes (`votes.py`), the first news day (2026-12-25, 8 stories, checked and merged); the news rules (`news/NEWS.md`, `JOB.md`, `check.py`, `merge.py`, `look.py`); in `work_texts.py` the unions, 30 strikes and the four commentary blocks. All research (`facts/W1` to `W11.json`) is in. The texts build; `texts --check` hasn't been run on the new ones.
- **To write:** `RIGHTS` in `work_texts.py` (empty; list of `(title, [(question, answer, [sources])])`, facts in W5, W9 and W7 for farm workers) and `EXPLAIN` (empty; keys `work-<topic>`). Figures of the 2017 labour reform that still need a source: probation, overtime, leave per month (its official compilation leaves out the amended articles: read the amended Laws 80, 180 and 379 at the Labour Department's library).
- **To check:** whether PC 1115 (abolishes the minimum wage commission; the House passed it in June 2026) became law. The minimum wage commission counts as standing until a source says otherwise. The Christmas bonus rules differ for people hired after the 2017 reform.
- **To add:** the bars for the share of workers in unions (`texts.work.density`) in the unions panel; a mention of `look.py` and noticel.com/feed/ in `NEWS.md`; tests (tab list, `#gobernacion` in tests that assume the governor tab, news, work, data) and the frame-rate test; screenshots, phone and desktop, both languages.
- **Then:** merge into `main`; declare the artifact's database before sending the code (rules: `news` and `news_meta`, read by viewers, written by the owner); send the changed files; write the news days and `news_meta/feed`; comment on issue 21; update `CLAUDE.md`; review the commentary with MrPTowers (above all the points on the leaderships of SPT, IBEW and AMPR); ask for the final OK on the nightly run at 8:40 PM.
- Raw files are git-ignored and gone with the container: the scripts name their sources. `raw/newsdb-boriken/` comes back by running `merge.py` on `news/work/2026-12-25.json`.

## State

- `main` is complete: the only half-done work is Borikén step 4, on its own branch. ATLAS - Red has the same data and page as `main`.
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
- **ATLAS - Borikén, step 4**: finish it, see above.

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
