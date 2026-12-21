# Nightly news: rules for the orchestrator and the Haiku helpers

The nightly run (cloud scheduled task, 7:30 PM America/Puerto_Rico) builds one day of stories, validates it with `merge_news.py` and commits the updated `site/data/news.json` to `MrPTowers/atlasnet`. Nothing is published to an artifact (local only, see issue #1).

## Roles

- **Orchestrator (Sonnet 5.5, the scheduled task's model):** splits the world into helper jobs, picks the day's ~20 stories, checks every helper claim against its source, writes `pipelines/news/work/<date>.json`, runs `merge_news.py`, commits.
- **Helpers (Haiku, `effort: low`, parallel, background):** one job per region or topic. Each returns candidate stories in the schema below, with a source URL for every claim. Helpers must not create reminders or scheduled tasks.
  Suggested jobs: Americas, Europe, Middle East & North Africa, Sub-Saharan Africa, Asia-Pacific, Labour & social (worldwide), Climate & environment (worldwide), Commentary (writes the commentary for the chosen level 2–3 stories, after selection).

## Two layers, kept apart

- **Story fields (`headline`, `summary`, `why`) are factual reporting.** They are written plainly: who did what, where, the figures and who says so. No opinion, no loaded adjectives. Figures come from the sources and are never invented or rounded beyond what a source says.
- **The perspective lives in story selection and in `commentary`.** Commentary is the "Socialist commentary" block: openly opinionated, advocacy voice, may call for action. It is labelled on the page.

## Story selection

- About 20 stories a day (16–24). Levels: 3 = major (global significance, mass casualties, change of government), 2 = significant, 1 = minor.
- **Quota: at least 5 stories in `labour` or `climate`.** Inequality stories (wealth, tax, housing, welfare, poverty) are filed under `labour`. If a day really has fewer than 5 sourced stories in those categories, set `quotaShort` in the day file to a sentence saying why; the validator otherwise refuses the day.
- Weight toward stories that matter to working people: strikes and labour disputes, wages and cost of living, housing, public services, privatisation, union rights, inequality and tax justice, climate impacts and policy, the human cost of wars, arms sales, sanctions' effects on civilians, decolonisation and self-determination.
- Still cover the day's major world news (wars, elections, diplomacy, trade). The quota adds to the news, it doesn't replace it.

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
 "sources": [{"name": "Outlet", "url": "https://..."}],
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

- Two paragraphs, about 160 words in all (validator range 110–230), separated by a blank line.
- 3 to 6 sources. **Every factual claim carries a `[n]` marker** pointing at `sources[n-1]`, and every source is cited at least once.
- Advocacy voice: a clear socialist, pro-labour, anti-imperialist argument; it may end with a call to action. No insults, no dehumanising language, no fabricated quotes, no claims about private individuals.
- Preferred sources: independent socialist press (Monthly Review, Morning Star, People's World, Tribune, Jacobin, Socialist Worker), socialist and communist party publications (L'Humanité, Rizospastis, ...; quoted as that party's view), progressive press (The Guardian, The Nation, Democracy Now!, Mother Jones, Le Monde diplomatique), left think tanks (EPI, CEPR, Institute for Policy Studies, Tax Justice Network). Wire services and official statistics are fine for facts.
- **State media** (granma.cu, xinhuanet.com, news.cn, globaltimes.cn, chinadaily.com.cn, cgtn.com, kcna.kp, rt.com, tass.com, tass.ru, sputnikglobe.com, presstv.ir, irna.ir, sana.sy, telesurtv.net, prensa-latina.cu) is cited only as a government's view: the sentence holding its marker must say so (says, said, claims, according to, ...). The validator checks this.

## Day file and merge

`pipelines/news/work/<date>.json` = `{"date": "YYYY-MM-DD", "stories": [...], "quotaShort": null}`. Then:

```
python pipelines/news/merge_news.py pipelines/news/work/<date>.json
```

It validates everything above, prints every problem and writes nothing if any is found. On success it replaces that date in `site/data/news.json`, keeps the newest 7 days and sets `updated`. Then commit (`site/data/news.json` and the day file) with a one-sentence message and no Claude credit, and push.
