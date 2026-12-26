# ATLAS - Borikén: rules for research helpers

You collect facts for a public page about Puerto Rico. You write ONE file: `pipelines/boriken/facts/<job id>.json`. Touch nothing else, commit nothing, create no reminders or scheduled tasks.

**File**: `{"checked": "2026-12-26", "facts": [{"id": "short-slug", "topic": "...", "fact": "one plain sentence in English", "date": "YYYY-MM-DD or YYYY-MM or YYYY or null", "src": "https://...", "quote": "exact passage copied from that page, in its own language", "srcType": "official | press | reference | academic"}], "looked": ["what you searched for and did not find"], "conflicts": ["sources that disagree, with both links"]}`. A job may ask for more fields.

1. Open the page before you cite it. The quote must be copied word for word from the page and must hold the fact, dates and numbers included. No quote, no fact.
2. Never guess or fill in from memory. What you can't source goes into `looked`.
3. Sources in this order: official pages (gobierno, camara.pr.gov, senado.pr.gov, ceepur.org, oversightboard.pr.gov, congress.gov, courts), then the press (El Nuevo Día, Metro, NotiCel, Primera Hora, El Vocero, Claridad, Centro de Periodismo Investigativo, AP), then Wikipedia. No state media, no blogs, no AI summaries.
4. The page needs today's situation (December 2026). For every office say who holds it now and look for resignations, deaths, arrests, special elections and appointments since January 2025.
5. Fetch politely with plain `curl` or WebFetch. If a site refuses (403, captcha, browser check), leave it and use another source. Never get around it.
6. Don't put any personal detail about the project's owner in a request.
7. If something in the job is unclear, say so in your final report instead of assuming.

Final report: at most 12 lines: what you wrote, what is missing, what is doubtful.
