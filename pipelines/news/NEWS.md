# Nightly news: rules for the orchestrator and the Haiku helpers

The nightly run (cloud scheduled task, 7:30 PM America/Puerto_Rico) builds one day of stories, validates it with `merge_news.py` and commits the updated `site/data/news.json` to `MrPTowers/atlasnet`. After the push it copies the days into the database of the artifact ATLAS - Red, which the live page reads. It never publishes or changes the artifact's page files.

## Roles

- **Orchestrator (Sonnet 5.5, the scheduled task's model):** splits the world into helper jobs, picks the day's ~28 stories, sets their levels, opens the sources and checks the helpers' claims (see Checking), writes `pipelines/news/work/<date>.json`, runs `merge_news.py`, commits.
- **Helpers (Haiku, `effort: low`, parallel, background):** one job per region or topic. Each returns candidate stories in the schema below, with a source URL for every claim. Helpers must not create reminders or scheduled tasks.
  Suggested jobs: Americas, Europe, Middle East & North Africa, Sub-Saharan Africa, Asia-Pacific, Labour & social (worldwide), Climate & environment (worldwide), Commentary (writes the commentary for the chosen level 2–3 stories, after selection).

## Two layers, kept apart

- **Story fields (`headline`, `summary`, `why`) are factual reporting.** They are written plainly: who did what, where, the figures and who says so. No opinion, no loaded adjectives. Figures come from the sources and are never invented or rounded beyond what a source says.
- **The perspective lives in story selection and in `commentary`.** Commentary is the "Socialist commentary" block: openly opinionated, advocacy voice, may call for action. It is labelled on the page.

## Story selection

- **About 28 stories a day (24–32; MrPTowers, 2026-12-26).** Ask each helper for 6 to 8 candidates. Too few left after checking: send a second round. Still under 24: fill up to 24 with stories 4 to 7 days old that no earlier day has, checked like the rest; the page shows their date. Only if that isn't enough either, a day may have fewer (never under 8): set `shortDay` in the day file to a sentence saying why. Never fill up with unchecked or trivial stories.
- **Nothing older than 3 days, except to fill a quiet day (above).** The event, or a real new development in it, happened within 3 days of the day's date, and at least one source was published in that window. A feature, anniversary piece or round-up published now about older events does not count. Every story source carries its publication date (`date`); open the page to read it, never guess it from a search result.
- Levels: 3 = major (global significance, mass casualties, change of government), 2 = significant, 1 = minor. **Set every level from the event alone, before any commentary is considered.** Never lower a level because commentary or a second source is missing: find it, or drop the story and name it in the final report.
- **Level 2 and 3 stories need at least two sources from different outlets.** Two sites carrying the same agency text count as one.
- **Quota: at least 5 stories in `labour` or `climate`.** Inequality stories (wealth, tax, housing, welfare, poverty) are filed under `labour`. If a day really has fewer than 5 sourced stories in those categories, set `quotaShort` in the day file to a sentence saying why; the validator otherwise refuses the day.
- Weight toward stories that matter to working people: strikes and labour disputes, wages and cost of living, housing, public services, privatisation, union rights, inequality and tax justice, climate impacts and policy, the human cost of wars, arms sales, sanctions' effects on civilians, decolonisation and self-determination.
- Still cover the day's major world news (wars, elections, diplomacy, trade). The quota adds to the news, it doesn't replace it.

## Never miss (MrPTowers, 2026-12-26)

Some news is too important to drop out on a busy day. Look for it every night, before choosing the rest:

- **War and intervention in the Caribbean and Latin America**: the United States threatening, preparing or carrying out an attack, blockade, landing or seizure (Cuba, Venezuela, Haiti, Panama, Mexico, Colombia, ...), troops, warships and bases used for it, airspace or shipping closed for it, embassies emptied, and what governments and movements answer. A threat, a deadline, a deployment or a denial is news before any shot is fired. Give the Americas helper this as its first question, and look yourself: `python3 -m pipelines.boriken.news.look war <3 days ago> <date>` (El Nuevo Día, Primera Hora, NotiCel and others), AP, EFE, Reuters, Al Jazeera, CBS, ABC, Miami Herald.
- **Any other state openly preparing to attack another**, by the same measure.

A real new step is level 2 at least, and level 3 when an attack is ordered, begun or announced with a date. It is a daily development, not a repeat: link the earlier days in `thread`. Say what is confirmed, by whom, and what is only a report. When this and another story compete for the last place, this one stays.

The day file must answer in `watch`: `{"stories": ["story-id", ...]}`, or `{"stories": [], "none": "what was looked at and why there is no story"}`. The validator refuses a day without it.

## Checking (orchestrator, before the merge)

- Level 2 and 3: open every story source and compare each figure, name, date and quote with the page. Level 1: open at least one source.
- A claim the page doesn't support is corrected or removed; a story whose page can't be opened needs another source or is dropped.
- Where sources give different figures, name both and who gives them.
- The final report lists what was dropped and why.

## Categories (`cat`)

| id | name | covers |
| --- | --- | --- |
| conflict | Conflict & security | wars, attacks, military moves |
| diplomacy | Diplomacy & alliances | summits, treaties, alliances, recognitions |
| trade | Trade, sanctions & energy | tariffs, sanctions, energy markets, trade deals |
| elections | Elections & leadership | elections, government changes, leaders |
| labour | Labour & social | strikes, unions, wages, cost of living, housing, welfare, inequality, health and education systems |
| climate | Climate & environment | emissions, climate disasters, climate policy, pollution, biodiversity |
| other | Other | anything else |

## Story schema (one object per story)

```json
{"id": "kebab-case-unique-for-the-day", "cat": "labour", "level": 2,
 "place": "City, Country", "lat": 48.85, "lng": 2.35,
 "countries": ["France"],
 "headline": "...", "summary": "3–4 sentences, factual", "why": "1 sentence, factual",
 "sources": [{"name": "Outlet", "url": "https://...", "date": "YYYY-MM-DD"}],
 "space": false, "thread": [],
 "conflict": ["conflict-id"],
 "commentary": {"text": "Paragraph one [1] ... [2].\n\nParagraph two ... [3].", "date": "YYYY-MM-DD",
                "sources": [{"name": "Outlet", "url": "https://..."}]}}
```

- `countries` must use the names in `site/data/countries.json` (properties.n). The story's own country comes first.
- `conflict` (optional): ids from `site/data/conflicts.json`, only when the story names a party or a place of that conflict and shares a country with it.
- `thread` (optional): earlier coverage of the same story in the last 7 days, as `[{"date": "YYYY-MM-DD", "id": "story-id"}]`.
- At least one story source must not be state media (list below).

## Commentary (level 2 and 3 stories only)

- **Theory is the baseline** (see the house rules in `CLAUDE.md`): argue from classic or modern socialist and communist theory, read on the page and cited (marxists.org, Monthly Review, ...). UN bodies, courts and governments are sources of facts, never the moral yardstick.

- Two paragraphs, about 160 words in all (validator range 110–230), separated by a blank line.
- 3 to 6 sources. **Every factual claim carries a `[n]` marker** pointing at `sources[n-1]`, and every source is cited at least once.
- Advocacy voice: a clear socialist, pro-labour, anti-imperialist argument; it may end with a call to action. No insults, no dehumanising language, no fabricated quotes, no claims about private individuals.
- Preferred sources: independent socialist press (Monthly Review, Morning Star, People's World, Tribune, Jacobin, Socialist Worker), socialist and communist party publications (L'Humanité, Rizospastis, ...; quoted as that party's view), progressive press (The Guardian, The Nation, Democracy Now!, Mother Jones, Le Monde diplomatique), left think tanks (EPI, CEPR, Institute for Policy Studies, Tax Justice Network). Wire services and official statistics are fine for facts.
- **State media** (granma.cu, xinhuanet.com, news.cn, globaltimes.cn, chinadaily.com.cn, cgtn.com, kcna.kp, rt.com, tass.com, tass.ru, sputnikglobe.com, presstv.ir, irna.ir, sana.sy, telesurtv.net, prensa-latina.cu) is cited only as a government's view: the sentence holding its marker must say so (says, said, claims, according to, ...). The validator checks this.

## Day file and merge

`pipelines/news/work/<date>.json` = `{"date": "YYYY-MM-DD", "stories": [...], "quotaShort": null, "shortDay": null, "watch": {"stories": ["..."]}}`. Then:

```
python pipelines/news/merge_news.py pipelines/news/work/<date>.json
```

It validates everything above, prints every problem and writes nothing if any is found. On success it replaces that date in `site/data/news.json`, keeps the newest 7 days and sets `updated`. Then commit (`site/data/news.json` and the day file) with a one-sentence message and no Claude credit, and push.

## Copy to the live page (after the push)

Only when the day reached `main`. The artifact is ATLAS - Red, slug `9d053da5-a8cd-4075-b824-16caf6d55dd2`; the tools are the claude-artifacts MCP tools (`mcp__claude-artifacts__db_list`, `db_get`, `db_write_files`, `db_write`; load them with ToolSearch).

1. From the pushed `site/data/news.json`, write one file per day into the git-ignored folder `raw/newsdb/`: `<date>.json` = `{"date", "stories"}`, and `feed.json` = `{"updated"}`.
2. Read the versions of the documents already there: `db_list` on `news` (with `as_file: true`, so the stories don't fill the context) and on `news_meta`.
3. In one `db_write_files` call, `set` `news/<date>` for **every** day in the file and `news_meta/feed`, with `ifVersion` for each document that already exists. Rewriting all of them repairs a night that failed.
4. Read today's document back and report its story count.

Write nothing else, and never delete older days. If a tool is missing or a write is refused, report the exact error and stop; no scripts, tokens or other ways around it. The next evening repairs it.
