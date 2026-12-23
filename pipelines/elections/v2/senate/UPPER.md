# Elections v2, step 2: upper houses (helper rules, 2026-12)

You research the latest upper-house (Senate) election for 1 or more countries. Work from the repository root the root of this repo. W = `pipelines/elections/v2`. Read `W/ELECTIONS_V2.md` first: its rules on sources (official first, Wikipedia as marked fallback), certification, regions, the half-of-votes rule, parties (1% and more, rest in Others), plain curl, downloads in `/tmp/elv2/<ISO3>/`, `sourceType` and notes all apply. This file changes only the following.

- Input: `W/senate/jobs/<JOB>.json` = `{"job", "countries": [{"iso3", "country", "regions": [...], "calendar": <what our calendar says, unverified>, "lowerHouseParties": [<name, short, color used in our lower-house result>]}]}`.
- Output: `W/senate/out/<ISO3>.json` (never touch `W/out/`). Check: `python3 W/senate/validate.py W/senate/out/<ISO3>.json`. Fix every ERROR; explain every WARNING in notes.
- One election per country, key `senate`: the latest upper-house election by direct popular vote whose result is certified or officially final. A newer election that is not certified yet: keep the one before and say so in `newerUncertified` ("2026-11-29, reason") .

## Owner's rules for upper houses

1. **Null with `senate_reason` and a source** when: members are not directly elected; voters have no separate Senate ballot, so the figures only repeat another election (one ballot shared with the president or lower house; check this for every country); the chamber is non-partisan; or only seats, not votes, are published.
2. **Partial renewals** (a third or half of the chamber): use the latest certified round only. Put which seats were up in `scope` (e.g. "34 of 100 seats: class 1 plus one special election"). List the map regions that had no election in that round in `notUp`. The half-of-votes rule is measured on the votes cast in that round.
3. **Two rounds:** use the first round (every seat that was up). Say so in `vote` and set `flags` to include "first-round".
4. **Several votes per voter** (block vote, limited vote): sum all candidate votes of each party, and include "multi-vote" in `flags`. Independents are one "Independent" entry (short "IND").
5. Systems with a party list plus constituency seats: use the vote that covers the whole country (normally the list vote) and name it in `vote`. If there are two nationwide ballots (e.g. Japan), use the proportional list vote and say so.
6. By-elections held separately from a regular round are not used. Special elections held on the same day as the round are included, and named in `scope`.
7. Use the same `short` and `color` as `lowerHouseParties` when it is the same party or alliance.
8. **Regional leaders:** any party that comes first in a region is listed by name in `national` (and in the regions), even under 1% nationally. It must never be hidden inside Others.
9. If a rule doesn't fit a country, or two readings are possible, stop on that country and describe the choice in your reply. Do not decide it yourself.

## Output shape

```json
{
 "iso3": "XXX", "country": "...",
 "senate": {
   "name": "2025 ... Senate election", "date": "YYYY-MM-DD", "body": "Senate", "vote": "short description, under 48 characters",
   "scope": "all 72 seats", "notUp": [], "flags": [], "newerUncertified": "",
   "certified": "YYYY-MM-DD, <body>", "sourceType": "official",
   "national": [{"party": "...", "short": "...", "pct": 24.0, "votes": 1390000, "color": "#RRGGBB"}],
   "regions": {"<region id>": {"total": 123, "results": [{"short": "...", "pct": 31.2, "votes": 38}]}},
   "sources": ["https://..."], "notes": "..."
 },
 "senate_reason": "", "reason_sources": [],
 "checked": "2026-12-22"
}
```

`checked` is the date you did the check. When `senate` is null, `senate_reason` and at least one URL in `reason_sources` are required.

## Reply

One line per country: `<ISO3>: <name> (<sourceType>, regions n/N, scope)`, or `<ISO3>: none (<reason>)`; then open points and any owner decision needed.
