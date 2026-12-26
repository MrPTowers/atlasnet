# Economic blocs: helper rules (2026-12)

You research who belonged to a few economic organisations, and when, for ATLAS, a world map with a year-by-year timeline. Work from the root of this repo. W = `pipelines/orgs`.

**Read `pipelines/alliances/v2/ALLIANCES_V2.md` first and follow all of it** (sources, rows, old states, file format, replies), with these changes:

- **Input** `W/jobs/<JOB>.json` (id, name, `ask`). There is no `current` data: start from the organisation's own list.
- **Output** `W/out/<id>.json`, checked with `python3 -m pipelines.orgs.validate W/out/<id>.json` and then `python3 -m pipelines.orgs.check W/out/<id>.json` (opens each source and looks for your `quote`). Fix every ERROR and every quote that is not found; explain what is left in `gaps`. Touch nothing else.
- **Every row also has `quote`**: the exact passage (5 to 30 words, copied, not translated or joined) from the `src` page that shows this membership or its date. A table row counts. If membership and date come from two pages, `src` and `quote` are for the date.
- **Never write a date, country or passage from memory.** A date you can't find in a source: use the founding date only if the source calls the country a founding member; otherwise put the first year a source lists it as a member and say so in `note`.
- **Unclear membership**: the organisation's own current official list decides, and the note states the dispute. An exit counts from the day it takes legal effect; the announcement goes in the note. If the organisation's own pages contradict each other, report it in your reply.
- `status`: `member`, `observer` (also: applicant with observer seat), `partner` (associate or partner states with a formal status) or `suspended`.
- **Territories** are listed only when the organisation's own rules cover them, with `"as": "<sovereign>"` when they are covered as part of it, or without `as` when they are members in their own right.
- `officialCount` counts countries; if a union is itself a member (the European Union in the G20 or WTO), say so in `gaps` and don't count it.
- `votes` (only if the job asks): `{"asOf": "YYYY-MM-DD", "src": "https://...", "what": "voting power", "rows": {"China": 26.5}}`, percent of total votes, as published.
- `changes` can be `["new file"]`. Downloads go under `/tmp/orgs/<id>/`.
- Plain `curl` with its default user agent, always. A site that refuses is left alone.
- `purpose`: one or two factual sentences on what the members agreed to do. `predecessor`: null or its name with a source.
