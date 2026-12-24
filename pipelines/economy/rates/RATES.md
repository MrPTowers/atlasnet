# Central bank policy rates: helper rules (issue #2, 2026-12)

The BIS file covers about 40 central banks. This folder holds the rest, one sourced figure per central bank.

- Input: `pipelines/economy/rates/jobs/<JOB>.json`, a list of {country, currency}.
- Output: `pipelines/economy/rates/out/<JOB>.json`, valid JSON, saved after every few countries:
  `{"<country exactly as in the job>": {"rate": 7.5, "since": "YYYY-MM-DD", "bank": "Central Bank of X", "name": "Monetary Policy Rate", "source": "https://...", "official": true, "quote": "exact words copied from the page, with the figure"}}`

Rules
1. `rate` = the official policy rate in percent in force today: the rate the central bank itself calls its policy, key, base, repo, refinancing, bank or discount rate. Never a market, lending, treasury bill or interbank rate.
2. `since` = the date of the latest decision you read, or the date the rate took effect. A page that shows only a month: `YYYY-MM`.
3. Source order: the central bank's own site; then the IMF, a government site or the bank's published statement elsewhere; then Reuters, AP, AFP, Bloomberg or a national newspaper; Wikipedia last. Set `official` to false for anything that is not the central bank's own page. Trading Economics, CEIC, cbrates and similar aggregators are not sources: use them only to find the decision, then open the bank's page.
4. Open the page and copy the passage with the figure into `quote`. A search-result snippet is not a source.
5. Prefer 2026 decisions. If the newest you can verify is from 2025, give it with its date. Older than 2025-01-01: `{"rate": null, "note": "latest found: ... (date)", "source": "https://..."}`.
6. No policy rate (currency board, hard peg without a rate, targets the exchange rate or money supply): `{"rate": null, "note": "one plain sentence saying why", "source": "https://..."}`.
7. Never guess or estimate. Not verified: `{"rate": null, "note": "not verified"}`.
8. If a site refuses you (403, captcha), note it and use the next source. Never change the user agent or work around a block.
9. Read pages and PDFs with `python3 pipelines/economy/rates/look.py <url> '<regex>'`: it turns a PDF into text and prints the passages around each match (e.g. `'policy rate|taux directeur|tasa de pol'`). Most central banks publish the decision as a PDF. If the home page doesn't show the rate, look for "monetary policy", "press releases", "MPC statement" on it.
10. Before you finish: `python3 pipelines/economy/rates/check.py <JOB>`. Every quote must be on its page, word for word, and contain the rate. Fix or drop what fails. `NOPAGE` = the site refuses scripts: look for another source.

## Second pass (jobs S1-S4)

`firstPass` = what the first pass found, if anything. For those, look for a newer decision and write the entry only if you find one or a better source. For the rest, search again with look.py.

## Third pass (jobs T1-T4): the newest decision

The ordinary search shows old decisions: six of six rates checked by hand had moved since. For every country in the job:

1. WebSearch with `mode: "extended"`, one query per country: `<central bank> <name of the rate> December 2026 decision` (in the country's language where that helps).
2. Find the newest decision (or the page that shows the rate in force now), open it with look.py, and copy the quote. `since` = the date of that newest decision. A hold counts: it confirms the figure on that date.
3. `found` = what earlier passes have. If the newest decision confirms it, write the entry with the new date and source. If you find nothing newer than `found`, leave the country out of your file.
4. Reports of a newer level that you can't open or that contradict each other: `{"rate": null, "note": "not verified: ..."}`. An old figure must not stand when a newer one is reported.
5. A country with `found: null` and no verified figure: `{"rate": null, "note": "not verified"}`, or rule 6 when it has no policy rate.
