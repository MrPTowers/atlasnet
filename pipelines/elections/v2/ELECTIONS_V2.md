# Elections v2, step 1: verify and refresh (helper rules, 2026-12)

You check the election results ATLAS already has for 1 or 2 countries, refresh them where they are out of date, and add regional figures where they can be found. Today is 2026-12-22. Work only from pages you actually open and read; never fill a number from memory, never use a search-result snippet as a source, never estimate.

Work from the repository root: `cd the root of this repo`. W = `pipelines/elections/v2`.

- Input: `W/jobs/<JOB>.json` = `{"job", "countries": [{"iso3", "country", "regions": [{"id","name","also"}], "current": <the file ATLAS has now, or null>}]}`.
- Output: one file per country, `W/out/<ISO3>.json`. Save after each country.
- Downloads: `/tmp/elv2/<ISO3>/` only. Delete large unzipped data (over ~200 MB) once you have summed it; keep your python scripts there. Write no other files. Do not create reminders or scheduled tasks. Do not commit.
- Check each output: `python3 W/validate.py W/out/<ISO3>.json`. Fix every ERROR; explain every leftover WARNING in notes.

## What to do, per country

Two elections: **legislative** (latest lower-house / unicameral election by direct popular vote whose result is certified or officially final; the party-list vote in mixed systems; single-member systems: each party's constituency votes summed) and **presidential** (latest certified direct election of the head of state, final round; for territories a directly elected governor / head of government). Use null with `legislative_reason` / `presidential_reason` when there is none (president elected by parliament, non-partisan legislature, no elections since a coup ...).

1. **Newer election?** Check whether a newer election of that kind has been held and certified since the one in `current` (the electoral commission or Wikipedia's list of elections for the country). Certified/final means: the commission, constitutional court or gazette published final results, or a reliable news report says they were certified or proclaimed. If yes, replace the election with the newer one. If it was held but is not certified yet, keep the current one and say so in notes. A Wikipedia page citing a provisional or preliminary count is not certified: in that case, and when `current` is null for that reason, keep it null with the reason. Known pending in early December: Brazil 2026 (certification due 18 Dec 2026), Spain 29 Nov 2026, US House 2026: check them.
2. **Re-read the figures.** For the election you keep, open its results:
   - first the **official** source (electoral commission, court, gazette; local-language pages are fine). Try plain curl: `curl -sL --max-time 40 "<url>"`. Try at least two official pages before falling back.
   - else **Wikipedia**, any language (English, or fr./es./pt./ru./ar./de. ... for regional tables): `curl -sL "https://<lang>.wikipedia.org/w/index.php?title=<Title>&action=raw"`; cite the normal /wiki/ URL. Percent-encode parentheses in titles (%28 %29).
   - Set `"sourceType"` on the election: `"official"` if the national figures come from an official page, `"wikipedia"` otherwise (`"other"` for news or academic data).
   - Compare every national figure (pct, votes) and every regional figure with `current`. **The source wins**: where it differs, use the source's figure and log it in `changes` (below). Small rounding differences (≤ 0.05 points) are not changes: keep the source's figure without logging.
3. **Regions.** `regions` in the job are ATLAS's map regions (states/provinces). If `current` has `regions: {}` (national only), look again for regional results (official results by province/region; Wikipedia "Results by province/region/district/department"). If the official units are smaller (districts, constituencies, communes), add them up into the job's regions with a python script and say so in notes. If the units cannot be added into the job's regions, or no regional breakdown exists, keep `regions: {}` and say why. If the job has no regions, `regions` must be `{}`. Owner's rule: fill regions only when the regions you can fill hold at least half of the national valid votes; otherwise use `regions: {}` and say in notes which regions could be filled.
4. **Parties.** Every party/candidate with at least 1% nationally; the rest in one `{"party": "Others", "short": "Others"}`. `short` must be unique and every short used in a region must exist in `national`. Percentages are of valid votes. Keep each party's `color` from `current` when the party is the same; leave `color` out for new parties.
5. Parse tables with python; do not retype numbers by hand where you can avoid it.

Use plain curl only: never set or change the user agent or other request headers. If you need a decision from the project owner or an action is blocked, stop and say so in your reply instead of working around it.

## Output shape

```json
{
 "iso3": "PER", "country": "Peru",
 "legislative": {
   "name": "...", "date": "YYYY-MM-DD", "body": "...", "vote": "...", "certified": "YYYY-MM-DD, <body that certified>",
   "sourceType": "official",
   "national": [{"party": "...", "short": "...", "pct": 24.0, "votes": 13900000, "color": "#RRGGBB"}],
   "regions": {"<region id>": {"total": 1234567, "results": [{"short": "...", "pct": 31.2, "votes": 385000}]}},
   "sources": ["https://... (the page(s) with the figures)"], "notes": "which pages were tried, which won, gaps"
 },
 "presidential": { ... same, plus "round": "second round" and "candidate" per national entry ... },
 "legislative_reason": "", "presidential_reason": "",
 "changes": [{"election": "legislative", "what": "national RN pct" , "old": 33.15, "new": 33.21, "source": "https://..."},
             {"election": "presidential", "what": "replaced 2021 election with 2026 election (certified 2026-07-12)", "old": null, "new": null, "source": "https://..."},
             {"election": "legislative", "what": "regions added (12 of 14)", "old": null, "new": null, "source": "https://..."}],
 "checked": "2026-12-22"
}
```

`changes` lists every figure or election you changed (empty list if everything matched). Region figure changes may be summarised per region ("FR-59: 5 figures changed") rather than one line per number.

## Reply

One line per country: `<ISO3>: legislative <name> (<sourceType>, regions n/N), presidential <name> (...); changes: <count>; open: <short list>`.
