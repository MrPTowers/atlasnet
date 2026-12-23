# Elections v2, step 3: referendums (helper rules, 2026-12)

You research the latest national referendum for a few countries or territories. Work from the repository root the root of this repo. W = `pipelines/elections/v2`. Read `W/ELECTIONS_V2.md` first: its rules on sources (official first, Wikipedia as marked fallback), certification, regions, the half-of-votes rule, plain curl (never change the user agent), downloads in `/tmp/elv2/<ISO3>/`, `sourceType` and notes all apply. This file changes only the following.

- Input: `W/referendum/jobs/<JOB>.json` = `{"job", "countries": [{"iso3", "country", "regions": [...], "lead": <the vote we think is the latest, unverified>}]}`.
- Output: `W/referendum/out/<ISO3>.json` (touch no other files in W). Check: `python3 W/referendum/validate.py W/referendum/out/<ISO3>.json`. Fix every ERROR; explain every WARNING in notes.
- One vote per country, key `referendum`: the latest nationwide (or territory-wide) popular vote on a question, held since 1 January 2016, whose result is certified or officially final. Check for a later one than `lead` (e.g. "Referendums in <country>" on Wikipedia, the commission's site). A later one that is not final yet goes in `newerUncertified` ("2026-11-28, reason").

## Owner's rules

1. **Several questions on one day:** use the question with the highest turnout (most votes cast; on a tie, the one listed first officially). Put the other questions, with their Yes/No percentages, in `others` as short strings.
2. **Options:** Yes/No (also For/Against) votes use exactly `short` "Yes" and "No". A third choice printed on the ballot ("No opinion", "Neutral") is its own entry and counts in the shares; blank or spoiled papers do not. If voters chose between named options, list each option as its own entry with a clear short name, no colour.
3. **Percentages are of valid votes** (Yes + No, or all options); blank and invalid ballots are left out and mentioned in notes if over 2%.
4. **Turnout:** give `turnout` (percent of registered voters) and, where the law sets a minimum turnout or approval, `rule` in plain words ("50% turnout needed"). `outcome` is one of: "approved", "rejected", "not valid" (the minimum was not met), "advisory" (not binding; say which side won in notes).
5. **Boycott or restrictions:** if the main opposition boycotted, or independent observers or courts said the vote was not free, or the figures are seriously disputed, write one neutral factual sentence in `context` (under 90 characters, e.g. "Main opposition parties boycotted the vote") and its source in `contextSource`. A page you opened must say it. No adjectives, no opinion. Otherwise leave both "".
6. **Not used:** regional or local votes, votes held under occupation or by breakaway authorities, party votes, opinion polls, and postponed or cancelled votes.
7. `question` = what was asked, in plain English, under 120 characters.
8. **Null with `referendum_reason` and `reason_sources`** when no such vote qualifies.
9. If a rule doesn't fit, or two readings are possible, stop on that country and describe the choice in your reply. Do not decide it yourself.

## Output shape

```json
{
 "iso3": "XXX", "country": "...",
 "referendum": {
   "name": "2022 ... constitutional referendum", "date": "YYYY-MM-DD", "question": "...",
   "turnout": 51.2, "rule": "", "outcome": "approved", "others": [], "context": "", "contextSource": "", "newerUncertified": "",
   "certified": "YYYY-MM-DD, <body>", "sourceType": "official",
   "national": [{"party": "Yes", "short": "Yes", "pct": 61.2, "votes": 123456}, {"party": "No", "short": "No", "pct": 38.8, "votes": 78901}],
   "regions": {"<region id>": {"total": 123, "results": [{"short": "Yes", "pct": 60.1, "votes": 74}, {"short": "No", "pct": 39.9, "votes": 49}]}},
   "sources": ["https://..."], "notes": "..."
 },
 "referendum_reason": "", "reason_sources": [],
 "checked": "2026-12-22"
}
```

`checked` is the date you did the check. If no certification date can be found, say so honestly in `certified`.

## Reply

One line per country: `<ISO3>: <name> (<sourceType>, regions n/N, outcome, turnout)`, or `<ISO3>: none (<reason>)`; then open points and any owner decision needed.
