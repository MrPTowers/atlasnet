# Handoff: where ATLAS (socialist edition) stands

Written 2026-12-24, last updated 2026-12-26, so that a new chat can go on without the old one. `CLAUDE.md` holds the lasting rules; this file only the current state. Update it, or empty it, when it is out of date.

## ATLAS - Borikén: steps 1 to 4 done (2026-12-26)

The Puerto Rico page ([issue 21](https://github.com/MrPTowers/atlasnet/issues/21)), a private artifact since 2026-12-26; `CLAUDE.md`, "ATLAS - Borikén", says how it is built. Step 1 = elections for governor, status votes, mayors, legislature, "Who really decides", with texts and commentary in Spanish and English.

- The commentary was reviewed with MrPTowers on 2026-12-26; the agreed line is in `pipelines/boriken/DECISIONS.md`.
- Step 2 = "Economía" (15 measures by municipality) and "Junta y deuda" (charts, timeline). Its four commentary blocks (econ, tax, debt, light) were reviewed with MrPTowers on 2026-12-26 (positions in DECISIONS.md).
- Step 2 gaps: no outages by municipality (LUMA files districts only); no residence of Law 22 investors by municipality; exempted taxes only for the ten largest municipalities; no debt figures year by year (GAO charts only; the budget portal and gao.gov refuse automated requests); no population series before 1920 (the 1899 and 1910 figures found don't add up to the island).
- Watch: LUMA's request for reconsideration (filed 2026-12-07) after the Supreme Court voided its contract extension on 2026-11-25; PREPA's debt plan. Both stand in econ_texts.py (TIMELINE, CMT light).
- Step 3 = "Tierra y bases" (bases, Vieques and Culebra, contamination, wars; farms, coast, protected land). Its five commentary blocks (mil, vieques, toxic, wars, land) were reviewed with MrPTowers on 2026-12-26 (positions in DECISIONS.md).
- Step 3 gaps: the list of bases is not complete (no usable source for Fort Brooke, Henry Barracks, Tortuguero, Sabana Seca's dates, Isla Grande); PFAS at the bases (the Army's pages refuse scripts); cancer by municipality; dead in Iraq and Afghanistan; JROTC and enlistment figures; the share of land the military once held; farm counts 1910-2012; imported food rests on one 2020 study; no recent source for Playas pa'l Pueblo, Sol y Playa (2023), Isabela Reefs (2025) and Playuela (2017). The page of the Centro de Periodismo Investigativo on the seed companies is behind a browser check, so its passage can only be checked by hand.
- Watch: the forces at Roosevelt Roads and any new use of Vieques; Esencia (location approved in July 2026, residents weigh a lawsuit, Law 82 of 2026 asks a bond); PC 25 on the shoreline; automatic draft registration (announced for December 2026, not confirmed as begun); AES. All in land_texts.py.
- Step 4 = "Noticias" and "Trabajo" (2026-12-26). Its four commentary blocks (work-jobs, work-unions, work-fights, work-rights) were reviewed with MrPTowers on 2026-12-26 (positions in DECISIONS.md). The three commentaries of the first news day were not part of that review.
- The nightly Borikén news run (8:40 PM, Puerto Rico time) was approved and created on 2026-12-26. MrPTowers has to add the repository in its settings (a task created from a chat starts without one). Then read the report of its first run (that evening) and look at the page the next day.
- Step 4 gaps: no union count for the island after 2014; no votes of the public sector; how several strikes ended (UPR workers' union, September 2026, among others); members of several unions; no figures on deaths at work.
- Gaps: no verified full list of board members; no registered-voter figure for 1967; the campaign and aftermath of the 1993 vote; the names of the write-in candidates. `facts/P7.json` (list of governors, parties) is not used yet.
- Changing the year is one repaint of about 50 ms on a desktop and 220 ms on a 4x slowed phone, without a graphics card; not yet tried on a real phone.

## State

- `main` is complete: nothing is uncommitted and no work is half done. The branch `boriken-step4` holds nothing that `main` lacks; deleting it is MrPTowers' call. ATLAS - Red has the same data and page as `main`.
- The five scheduled tasks run on their own (`CLAUDE.md`, "Scheduled tasks"). The economy task was tested in the cloud on 2026-12-24: it pushed and updated the live page by itself.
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
- **ATLAS - Borikén**: the first nightly run (2026-12-26) worked: 13 stories, 5 with commentary, on main and in the database; Red had 28 under the new numbers. Both had the Cuba stories and answered `watch`. Watch the balance: 4 of Borikén's 5 main stories were about Cuba or troops, and only one story was `labour`.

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
