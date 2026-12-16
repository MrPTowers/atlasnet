# Helper briefs

At most 2 helpers per run. Each starts cold: it hasn't seen CLAUDE.md's reasoning,
the issue thread or your triage, so the brief must carry what it needs. Pack
several issues of the same kind into one helper rather than spending both
helpers early.

Spawn with the Agent tool, `run_in_background: true`:

| Kind | model | effort | Use for |
| --- | --- | --- | --- |
| Research | `haiku` | `low` | Finding sources and figures for data-gap issues; checking whether a blocked site or a certification is available now |
| Coder | `sonnet` | `medium` | A fix, test investigation or analysis in files the orchestrator isn't touching |

Never `opus`.

## Rules every brief includes

Paste these into every brief, adjusted only where marked:

```
Ground rules:
- Repo: C:\Users\uriel\source\atlasnet (ATLAS, a static globe page in site/ + JSON data).
- Do not commit, push, publish to the artifact, or comment on / close / create GitHub issues.
  Report back instead; the orchestrator does all of that.
- Do not create scheduled tasks, reminders, loops or wakeups.
- Do not spawn subagents.
- Only edit the files listed under "Files you may edit". If the fix needs another file,
  stop and say which and why.
- Never invent or estimate a figure. Every factual claim needs a source URL. Seats and
  results count only from certified / officially final sources. A gap stays a gap.
- Do not change how the page looks beyond what the issue asks (sizes, colours, text,
  layout); if the fix seems to need it, describe the option instead of doing it.
```

## Research brief template

```
Task: find sourced data for these ATLAS issues. Read each issue first:
  gh issue view <N> --repo UriFuentes/atlasnet --comments
Issues: #A (<one line: what is missing>), #B (...)

For each item, find an official or primary source (government, parliament, electoral
commission, UN body, treaty depositary, the organisation's own site). Wikipedia only
when nothing primary is reachable, and say so. If a site blocks you (403, captcha),
note it and try the next source; don't work around the block.

Write results to <scratchpad>/research_<issue>.json:
  {"issue": N, "items": [{"what": ..., "value": ..., "source": "<url>",
    "quote": "<short supporting text from the page>", "retrieved": "<YYYY-MM-DD>"}],
   "not_found": [{"what": ..., "tried": ["<url>", ...], "why": ...}]}

Reply with a short summary per issue: found / partly / not found, and the file path.
```

## Coder brief template

```
Task: fix ATLAS issue #N: <title>.
Read it first: gh issue view N --repo UriFuentes/atlasnet --comments
What the orchestrator knows so far: <repro result, suspected cause, measurements>.

Files you may edit: <exact list, none of which the orchestrator is editing>.
Context: <the CLAUDE.md section(s) relevant to this code, pasted or summarised>.
Local server: http://localhost:8765 serves site/ (already running). Tests: <exact
pytest / perf command>.

Done means: <the test passes N full runs in a row / the perf script shows X ms or less /
the pipeline's validate.py passes>. Find the root cause before changing code. If you
can't get there, stop, revert your edits and report what you measured and ruled out.

Reply with: root cause, the change (files + short description), the exact commands you
ran and their results (pass counts, before/after numbers), and anything you noticed
that looks like a separate problem.
```
