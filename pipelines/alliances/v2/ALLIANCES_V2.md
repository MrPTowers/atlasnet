# Alliances v2: helper rules (2026-12)

You research the membership history of a few security or political groups for ATLAS, a world map with a year-by-year timeline from 1946 to today. Work from the root of this repo. W = `pipelines/alliances/v2`.

- **Input:** `W/jobs/<JOB>.json`: for each group the id, name, special instructions (`ask`) and `current`, the data on the site now. `current` is unverified: check every row, fix what is wrong, add what is missing.
- **Output:** one file per group, `W/out/<group id>.json`. Touch nothing else in the repository. Check it with `python3 W/validate.py W/out/<id>.json`; fix every ERROR and explain every WARNING in `gaps`.
- **Never invent** a member, date or status. What you can't source is left out and named in `gaps`.

## Sources

1. The group's own website, or the treaty depositary (UN Treaty Collection, OAS, a foreign ministry's treaty pages).
2. Government pages; court or parliament records.
3. Encyclopedias (Britannica), academic databases, reputable news agencies.
4. Wikipedia only when nothing better opens. Then set `"wiki": true` on the row.

A source is a page you opened and read, never a search snippet. State media (Xinhua, TASS, KCNA, Granma, Telesur) may only be used for what that government says. Use plain `curl` and never change the user agent or headers. If a site refuses (403, bot check), do not work around it: use the next source and say so in `gaps`. Save downloads under `/tmp/alv2/<group id>/`. PDFs: `/tmp/elv2/venv/bin/python -I` has pypdf and pdfplumber.

## Rows

`{"n", "status", "from", "to", "as", "note", "src", "wiki"}`

- `n`: exactly as in `pipelines/alliances/country_names.txt`.
- `status`: `member`, `observer`, `partner` or `suspended`. Only formal tiers the group itself defines. No applicants, candidates, guests or cooperation programmes. `suspended` = still a member on paper but barred from, or has formally frozen, its participation.
- **One row per status period.** A change of status, exit, return, suspension or reinstatement starts a new row; periods of one country must not overlap.
- `from` / `to`: the date the status took legal effect for that country (entry into force, accession, decision date), as `YYYY-MM-DD` where a source gives the day, otherwise `YYYY-MM` or `YYYY`. If only a signing date is sourced, use it and say so in `note`. `to` is null while current.
- `note`: short and factual, or null. Needed for exits, suspensions, disputes, and partial participation (for example France outside NATO's integrated command 1966–2009).
- `src`: the page that states that membership and date.

**States that no longer exist.** Give one row per present-day country inside the old state's territory, each with `"as": "<old state>"` (Soviet Union, Czechoslovakia, Yugoslavia, Pakistan including today's Bangladesh until 1971, United Arab Republic, and so on). All rows with the same `as` count as one member. Leave `as` out for a state that still exists. West Germany is `Germany` with a note. A former state that can't be drawn (East Germany) goes in `unmapped`: `[{"name", "status", "from", "to", "note", "src"}]`, and so does a member that is not in `country_names.txt`. Colonies are never listed; if the treaty covered them, say so in a note on the colonial power's row.

**Disputed membership.** Follow the government that actually controls the country and explain the dispute in `note`. If it is unclear who that is, stop on that row and report it.

**History starts with the present treaty or organisation**, not predecessor bodies; name those in `predecessor`.

## File

```json
{
 "id": "nato", "founded": "1949-04-04", "ended": null, "hq": "Brussels",
 "purpose": "One or two factual sentences in your own words on what the treaty commits its members to.", "purposeSrc": "https://...",
 "predecessor": null, "predecessorSrc": null,
 "statusDefs": {"observer": {"text": "What this tier means in this group, one sentence.", "src": "https://..."}},
 "members": [], "unmapped": [],
 "treaties": [{"name": "...", "signed": "YYYY-MM-DD", "inForce": "YYYY-MM-DD", "ended": null, "partners": ["Japan"], "note": null, "src": "https://..."}],
 "psc": [],
 "officialCount": 32, "officialCountSrc": "https://...",
 "sources": ["https://..."],
 "changes": ["what you changed against `current`, one line each, with the reason"],
 "gaps": "Plain sentences: what could not be sourced, which sites refused.",
 "checked": "YYYY-MM-DD"
}
```

- `ended`: date a historic group was dissolved, else null.
- `statusDefs`: every non-member status you use. `treaties`: only for groups built on separate treaties, or where the job asks. `psc`: African Union only.
- `officialCount`: the number of current full members the group itself states (for a historic group, the number at its largest, with the year in `gaps`). `null` with a reason in `gaps` if it states none.
- Neutral wording in every text field: describe, don't judge, never copy sentences.

## If something doesn't fit

If a case has two reasonable readings, or you are blocked on something only the owner can decide, leave that row out, finish the rest, and describe the choice in your reply. Do not decide it yourself. No reminders, no scheduled tasks, no commits.

## Reply

One line per group: `<id>: N current members (official count M), rows, rows on Wikipedia`; then the important changes, open points and decisions needed.
