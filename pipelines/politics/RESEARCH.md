# ATLAS politics research: helper rules (2026-12 redo)

You research the current national government of 2 countries or territories for ATLAS, a news globe. Today is 2026-12-21. Work only from what you read on the web; never fill a field from memory. A blank (`null`) with a reason in `notes` is always better than a guess.

Do not create reminders, scheduled tasks or any files other than your output file. Do not commit.

## What is already done for you

A script (`wiki_chambers.py`) has read every chamber's seats and every party's left-right position from Wikipedia infoboxes. Your job file gives them to you under `script`: chambers with `name`, `type`, `total`, `source`, and `parties` with `name`, `short`, `seats`, `position`, and `wikiBloc` (Wikipedia's own government/opposition heading: a hint only). Chambers the script couldn't read carry `flags`.

You do **not** redo positions. You keep the script's chambers and parties as they are unless an official page shows they are wrong (see "Seats").

## Input and output

- Input: `pipelines/politics/v2/jobs/<JOB>.json`: `{"job": "...", "countries": [{"country", "territory", "sovereign"?, "script": {...}}]}`.
- Output: `pipelines/politics/v2/out/<JOB>.json`: a JSON array, one object per country, in input order. Save after each country. At the end run the checker (below).

## Sources, in this order

1. **Official**: the government's, president's or cabinet's site, the parliament's site, the electoral commission, the official gazette. Local-language official pages count: read them and write names in their usual English form.
2. **Wikipedia** (English, current article) where no official page loads or gives the fact. Mark it: the source URL is a wikipedia.org link.

Before falling back to Wikipedia, try **both** WebFetch and `curl -sL --max-time 40 "<url>"` in Bash (grep or a short python script over the HTML), on at least two official pages. Many official sites block WebFetch but load with plain curl; some build their tables in the browser and show nothing to either. Note in `notes` which official URLs you tried. Don't change curl's user agent. Wikipedia wikitext from the shell: `curl -s "https://en.wikipedia.org/w/index.php?title=<Article_title>&action=raw"`.

Spend about 6 to 12 reads per country. **Finish both countries**: an object with every field filled or explained is required for each one before you reply.

## Output object (exact keys)

```json
{
  "country": "<exactly as given>",
  "system": {"value": "<form of government in the source's own words (e.g. the infobox government_type, links stripped), never reworded>", "source": "<url>"},
  "leaders": {
    "headOfState": {"title": "<e.g. President, King>", "name": "<name>", "source": "<url>"},
    "headOfGovernment": {"title": "<e.g. Prime Minister>", "name": "<name>", "source": "<url>"}
  },
  "ruling": {"value": "<ruling party or coalition, short>", "source": "<url>"},
  "chambers": [ <the script's chambers, each party given "side" and "sideSource"; see below> ],
  "cabinet": [
    {"role": "Foreign affairs", "name": "<name or null>", "source": "<url or null>", "note": "<optional: exact title, acting, since when>"},
    {"role": "Defence", ...}, {"role": "Finance", ...}, {"role": "Interior", ...},
    {"role": "Labour", ...}, {"role": "Health", ...}, {"role": "Environment", ...}
  ],
  "elections": {
    "last": {"date": "<YYYY-MM-DD>", "what": "<e.g. 'Legislative election'>", "source": "<url>"},
    "next": {"date": "<YYYY-MM-DD, YYYY-MM or YYYY>", "what": "<...>", "source": "<url>"}
  },
  "notes": "<gaps and why, official URLs tried, caretaker governments, anything unusual>",
  "sources": ["<every url you used>"]
}
```

Each chamber in your output: copy the script's chamber, drop `article`, `flags`, `wikiBloc`, `wikiHeading` from it and its parties, add `"asOf": "<YYYY-MM-DD>"` (today's date for a Wikipedia composition, else the official page's date), and give every party `"side"` and `"sideSource"`.

## Rules

- **Leaders**: the people in office today, from the official government/president site where it loads. Acting holders count; say "acting" in the title. Territories: the territory's own leaders (Puerto Rico: Governor), with the sovereign's monarch or president as head of state unless the territory has its own.
- **side** for **every** party row, as of today, from the official cabinet page (which parties hold ministries), the coalition agreement, or the government's Wikipedia article; `sideSource` is that page:
  - `gov`: holds cabinet posts, is the ruling party, or formally belongs to the governing coalition. Find the full coalition list, not just the biggest party (e.g. every party of South Africa's Government of National Unity).
  - `support`: outside the cabinet but formally backs the government (confidence and supply, signed support agreement).
  - `opp`: every other party.
  - `none`: only independents with no known alignment, vacant seats, "others", appointed blocks with no party, speakers.
  - Presidential systems: the president's party and its formal allies are `gov`, even as a minority. One-party/dominant-party states: the ruling party and its allied, permitted parties are `gov`.
  - `wikiBloc` is Wikipedia's heading; use it as a starting point and confirm it.
- **Seats**: keep the script's numbers. If an official parliament page loads and shows a different current composition, use the official figures instead: set the chamber's `source` to that page, `"sourceType": "official"`, and explain in notes. `sourceType` always says where the seats come from: `official`, `wikipedia`, or `other` (a news site or any other non-official page). If the script's chamber has `flags` (no parties read, or seats don't add up), fill or fix the parties from the official page or the chamber's Wikipedia article, seats adding up to `total` (add "Vacant"/"Other" rows if needed). If the script listed no chamber or missed one (bicameral parliament with one chamber), add it the same way. Never use a provisional count or projection; if the latest election isn't certified yet, keep the previous composition and say so. A territory's chambers are its own legislature, never its sovereign's (the script gave the Faroe Islands and Greenland Denmark's Folketing: replace it with the Løgting / Inatsisartut). No legislature (dissolved, suspended, none exists): `"chambers": []` and say why.
- New parties you add get `"position"` copied from the party's English Wikipedia infobox "Political position" (first value of a range; "Syncretic"/"Big tent" → `big-tent`) with `positionSource`, or `null`.
- **Cabinet**: names only in `name` (no titles or brackets); the exact title, "acting" or a start date go in `note`. Match the post even if the title differs ("Home Affairs"/"Government" → Interior; "Treasury"/"Economy and Finance" → Finance; "Employment"/"Human Resources" → Labour; "Climate"/"Ecology" → Environment). One minister holding two posts: list them for both. A post that doesn't exist: `null`, listed in notes.
- **Elections**: `last` = the most recent national legislative or presidential election, whichever is later; `next` = the next scheduled one (legal deadline if no date is set). Electoral commission or official calendar where possible.

## Check before you finish

Run `python3 pipelines/politics/check_out.py pipelines/politics/v2/out/<JOB>.json` and fix what it flags, or explain each remaining flag in that country's notes.

## Final reply

One line: `<JOB> done: N countries, <path>; gaps: <countries with nulls, one or two words each>`.
