# Conflict fixes: helper rules (2026-12)

You check a few facts about armed conflicts for ATLAS, a public world map. Work from the root of this repo. Your job is `pipelines/conflicts/v2/fix/<JOB>.in.json`; write only `pipelines/conflicts/v2/fix/<JOB>.out.json`.

- A source is a page you opened and read, never a search snippet. Prefer UN documents (undocs.org, press.un.org, news.un.org, ohchr.org, ochaopt.org), icj-cij.org, governments, then major wires and research institutes. Wikipedia only to find the primary source, never as `src`. State media only for what that government says.
- Use plain `curl` and never change the user agent or headers. If a site refuses, use another source and say so in `notes`. Save downloads under `/tmp/confv2/<JOB>/`; read PDFs with `/tmp/elv2/venv/bin/python -I` (pypdf, pdfplumber).
- Never guess. What you can't source stays null, with the reason in `notes`. Neutral wording, in your own words.
- No reminders, scheduled tasks or commits.

Output: `{"job": "...", "items": [{"id": "...", ...only the fields asked for..., "notes": "..."}]}`

**`start`** `{"date", "label", "src"}`: when the war as people know it began, i.e. the outbreak of the fighting that has continued without a long break until today, not its latest escalation. `date` is `YYYY-MM-DD`, `YYYY-MM` or `YYYY`, as precise as the source. `label` is a short factual phrase. **`phase`** (same shape, or null): the latest major escalation, if it is much later than the start. **`roots`** (same shape, or null): an earlier origin of the dispute.

**`finding`**: does a UN General Assembly or Security Council resolution, or an ICJ judgment or advisory opinion, name one side of this conflict as aggressor or occupying power (words such as aggression, occupation, occupying Power, foreign occupation, or a demand that a named state withdraw its forces from the other's territory)? `{"found": true|false, "side": "<side id from the job>", "text": "<which text, its date, and what it says, one sentence>", "quote": "<the exact words, at most 25 words>", "src": "https://...", "latest": "<the newest resolution that repeats or changes it, with date>", "latestSrc": "https://..."}`. Statements by officials, special rapporteurs, commissions of inquiry or single governments do not count; mention them in `notes`. A draft that was not adopted does not count. If texts only address "all parties", `found` is false. If you are not sure the words are enough, give the quote and say so.

**Other fields** are described in the job.

Reply with one line per item, then anything the project owner must decide.
