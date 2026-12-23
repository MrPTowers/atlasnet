# Regional leaders fix (legislative results)

Owner's rule: any party that comes first in a map region is listed by name, even under 1% nationally; it must never be hidden inside "Others". Read `ELECTIONS_V2.md` for source, download and header rules.

Input `jobs/<JOB>.json`: per country, the regions of `out/<ISO3>.json` (legislative) where the pooled "Others" is the biggest entry. For each such region:
1. Open the source named in the file (its scripts and downloads may still be in `/tmp/elv2/<ISO3>/`) and find the largest single party, list or independent bloc inside Others.
2. If one of them beats every named party in that region, add it to `national` (party, short, national pct and votes; leave `color` out if unknown, do not invent one), subtract it from the national Others, and split it out of Others in **every** region where it has votes. Totals must not change.
3. If none of them beats the top named party, change nothing: list the region in `notes` as "Others is a pool; the largest single party is X".
4. If the source does not break Others down for that region, list it in a new field on the election, `"leaderUnknown": ["<region id>"]`, and say why in notes.
Log each country's change in `changes`, set `checked`, then run `validate.py`. Change nothing else. If you find another error, report it instead of fixing it.

Reply per country: which parties were added with their national share, which regions they lead, and which regions stay unknown.
