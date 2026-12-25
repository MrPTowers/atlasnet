# Handoff: where ATLAS (socialist edition) stands

Written 2026-12-24, so that a new chat can go on without the old one. `CLAUDE.md` holds the lasting rules; this file only the current state. Update it, or empty it, when it is out of date.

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

## Offered, not decided

Ask MrPTowers before starting any of these:

- **Economic organisations** globe mode (reuses the Alliances engine): the last planned phase.
- **For MrPTowers, before 15 January:** in the monthly economy task, step 6, add `data/trade-traffic.json` to the files for the live page. Until then the run updates ship traffic on main only.
- A scheduled refresh for the policy rates that aren't from the BIS.
- Deleting the first-generation policy-rate files (`pipelines/economy/make_rate_jobs.py`, `RATES.md`, `unions_to_extra.py`).
- Data gaps, each listed in its issue: #4, #5, #9, #10, #13, #14, #15, #16, #17.

## Small things to know

- Doubtful votes, old values kept: the date of the next parliamentary votes in Montenegro (30 June or 12 July 2027) and Angola (24 or 31 August 2027 at the latest); the days Brazil's and Bulgaria's 2026 presidential results were certified (official sites didn't open).
- Malaysia's cabinet is unsettled since Barisan Nasional left the government on 21 December 2026: the ministers shown are from before; check foreign affairs, defence and environment.
- Mongolia's finance and interior ministers rest on the press and Wikipedia: no official page naming them opened.
- Suriname's and Liberia's 2025 exports more than doubled in UN Comtrade; not checked against another source.
