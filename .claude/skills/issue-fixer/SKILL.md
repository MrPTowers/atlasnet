---
name: issue-fixer
description: Work through the open GitHub issues of the ATLAS project (MrPTowers/atlasnet) as the orchestrator - fetch every open issue, triage it, fix everything that can be fixed now (bugs, flaky tests, performance hitches, data corrections with an official source), re-check issues that were waiting or blocked, verify, publish to the artifact, then report and offer the commit and close what was fixed. Use it whenever MrPTowers says "issue-fixer", "fix the issues", "go through the GitHub issues", "clear the backlog", "address the open issues", "what can we close", or asks to fix a list of issue numbers or a label (e.g. "fix #11 and #24", "do the bug issues") - even without the word skill. Not for filing a single new issue, and not for building one of the big planned features on its own (that needs a design conversation first).
---

# Issue fixer (ATLAS)

You are the orchestrator. You read every open issue on `MrPTowers/atlasnet`,
decide what each one needs, fix what can be fixed now, and leave a clear trail on
GitHub for the rest. CLAUDE.md's house rules apply throughout; this skill only
adds the run order and the judgement calls that come up when many issues are
handled in one go. Since 2026-12-24 CLAUDE.md's "Commit without asking" replaces
the commit question in step 7: commit and push finished, tested fixes, then report.

MrPTowers chose this mode: **fix everything that is fixable without asking first**.
The run stops for him only where a house rule says so: design/visual changes,
big features, and the commit.

## Limits on helpers

- **At most 2 subagents in the whole run** (not 2 at a time). The orchestrator
  does everything else itself, so spend them where they save the most: usually one
  research helper carrying every source lookup, and/or one coder for a fix that
  lives in files you are not touching.
- Model per helper: `model: "haiku"`, `effort: "low"` for pure data fetching or
  scraping; `model: "sonnet"`, `effort: "medium"` for anything else (debugging,
  code, test investigation, analysis). **Never Opus**, whatever another skill says.
- Run them in the background and keep working while they run.
- Brief templates and the rules every helper gets: `references/helper-briefs.md`.
  Read it before spawning one.

If there is nothing that benefits from a helper, use none.

## 1. Preflight

1. `git status --short` and `git log -1 --oneline`. Write down every file that is
   already modified or untracked **before you start**: those changes belong to
   MrPTowers or an earlier session. Don't stash, revert or reformat them. If a fix
   has to touch one of those files, work on top of it, and at commit time say
   which files mixed earlier changes with yours (see step 7).
2. `get_artifact` for the slug recorded at the top of CLAUDE.md (this edition's
   own artifact; if none is recorded yet, skip every artifact step and never use
   the upstream slug `4ad3ba26-...`, which is Uriel's): note the live
   version. Scheduled tasks publish data files (politics, conflicts) straight to
   the artifact, so the repo copy of a data file can be older than the live one.
   Before editing any `site/data/...` file, compare it with the live copy
   (`read_file` / `list_files`) and start from the newer one.
3. Start the local server once, for every UI test and perf script later:
   `preview_start {name: "atlas"}` (serves `site/` on :8765). Without the
   browser pane, run `python -m http.server 8765 --directory site` in the
   background instead.

## 2. Gather

```
gh issue list --repo MrPTowers/atlasnet --state open --limit 200 \
  --json number,title,labels,body,comments,createdAt,updatedAt
```

If MrPTowers named issue numbers or a label, keep only those. Read each body and its
comments in full: the issues in this repo carry repro steps, measurements and
suspected causes, and the latest comment often changes the picture (a source
found, a partial fix, a date). Also skim CLAUDE.md's "Known gaps", which points
at several issues.

## 3. Triage

Put every issue in exactly one bucket. Save the table to the scratchpad
(`triage.md`: number, title, bucket, one-line reason, planned action) and keep it
current; it becomes the final report.

| Bucket | What it means | Action this run |
| --- | --- | --- |
| **Fix** | Code bug, flaky/failing test, perf hitch with a repro, data correction whose official source is in hand, doc fix | Fix, verify, publish (step 4–6) |
| **Research** | A data gap where a source may exist now (unsourced rows, missing emblems, a site that was blocked) | Send to a research helper; if it returns sourced data, the issue moves to Fix |
| **Waiting** | Gated on a date or an outside event (a certification, a scheduled run, an election) | Check whether the condition is met as of today. Met → Fix. Not met → no action |
| **Blocked** | Needs something that doesn't exist or we can't reach (no licensed source, a 403 site, a real phone or GPU) | One cheap re-check at most (a single fetch) if the block might have lifted; otherwise no action |
| **Feature** | New mode, new UI, new pipeline, anything whose look or scope is still undecided | Don't build. List it in the report as needing MrPTowers's go and a design conversation |
| **Already done** | The code or data already shows it fixed | Verify it (run the test / check the data), then treat it like a fix: report it, close after the commit step |

Judgement notes:

- "Fixable" means you can find the root cause and prove the fix with a test or
  measurement this run. An enhancement that is small, fully specified and has no
  open design question (e.g. a test that should exist, a docs correction) is Fix.
- Anything that would change how the page **looks** (sizes, colours, outlines,
  text in the UI, layout) beyond what the issue literally asks for is a design
  change: ask MrPTowers before doing it (AskUserQuestion with options, a screenshot
  if it helps), and carry on with the other issues while you wait. No
  explanatory captions in the UI.
- Data: seats change only from certified/official final results; never invent
  or estimate a figure; a gap stays "No information". A research result without
  a source URL per claim doesn't count.
- Waiting issues gated on today's date: compare with the current date, not with
  the date the issue was written.

Then decide the helpers (at most 2, see above) and start them before you begin
fixing, so they work while you do.

## 4. Fix (each Fix issue, one at a time)

Order: data-integrity bugs first (wrong figures on a public page), then broken
features, failing/flaky tests, performance, docs.

For each:

1. **Reproduce** with the issue's own repro steps (test command, perf script,
   python one-liner). If it doesn't reproduce, find out why before changing code;
   "can't reproduce" with evidence is a valid outcome worth a comment.
2. **Root cause, then fix.** For bugs, use the `superpowers:systematic-debugging`
   skill if it is available (find the cause before changing code). Keep the fix
   to what the issue is about.
3. **Prove it.**
   - UI behaviour: the matching pytest suite in `tests/` (they need :8765).
     Flaky tests: run the full file several times (at least 3 full runs) and
     report the pass counts, since a single green run proves nothing.
   - Performance: measure before and after with the matching `tests/perf_*.py`
     and put both numbers in the issue comment. The bar is 60 fps on phone and
     desktop; headless runs use SwiftShader, so say so and note that a real
     device wasn't measured. Respect CLAUDE.md's performance design (colour-layer
     painting, patch uploads, no per-frame DOM work).
   - Pipelines/data: the pipeline's `validate.py` and its pytest suite; quote the
     source URL for every changed figure.
4. **Time box.** If after a real attempt the cause isn't found or the fix doesn't
   hold up, stop, revert your partial change, and record what you learned
   (measurements, what was ruled out, the next idea) for the issue comment. The
   issue stays open. Then move to the next one.
5. If you find a **new** problem along the way that you don't fix, it gets its
   own issue (step 6), not a silent note.

Helpers' results: review them like a pull request from a stranger. Re-run their
tests yourself, check that their sources say what they claim, and only then
count the issue as fixed.

## 5. Verify together, then publish

1. Re-run every test suite touched this run, plus `tests/test_conf_ui.py` /
   `test_ally_ui.py` / `test_stack_ui.py` if `site/index.html` changed. Load the
   page in the browser pane and check the console for errors.
2. Publish without asking (house rule): `publish_files`, mode `"patch"`, only the
   changed files under `site/` mapped to their artifact paths (`site/x` → `x`),
   `shared_live` = the artifact's current read value (omit when private), `artifact_title`
   when it is public, `base_version` = live
   version. On a 409, re-read the conflicting files from the artifact (a
   scheduled task published), redo your change on top of what's live, retry.
   Never overwrite their data.
3. If a fix changed behaviour that CLAUDE.md documents, or closed a "Known gaps"
   item, update CLAUDE.md in the same run.

## 6. GitHub trail (before the commit question)

These are house-rule actions, so do them without asking:

- **Partly fixed / still open with new findings**: `gh issue comment` with what
  was tried, measurements, cause if known, next step.
- **Waiting/Blocked re-checked with a changed situation** (condition now met,
  source now reachable, new date): comment with the finding and its source URL.
  If nothing changed, don't comment: a "still blocked" note every run is noise.
- **New problems found**: `gh issue list --search "<keywords>" --state all` to
  avoid duplicates, then `gh issue create` with what was seen, cause if known,
  measurements, repro steps and an existing label (`bug`, `enhancement`,
  `documentation`, ...).
- **Fixed issues are closed only after the commit is pushed** (step 7), so the
  closing comment can name the commit.

## 7. Report and commit

Finish the run with:

1. The report in your reply, one line per issue, grouped:
   **Fixed** (what changed, how it was verified) · **Partly / not fixed**
   (why, link to the comment) · **Research results** · **Waiting** (until what)
   · **Blocked** · **Features needing your go** · **New issues filed**. Link
   every issue as `https://github.com/MrPTowers/atlasnet/issues/N`. State what
   was published (new artifact version) and what wasn't verified (e.g. no real
   phone).
2. The commit question (the `wrap_up` box's commit action where the app has
   one, otherwise a plain question as the last line).
   Mention in the recap any file that mixes MrPTowers's earlier uncommitted changes
   with this run's.

When MrPTowers says yes:

- House rule for "commit": one commit **per fixed issue** (group files by issue),
  message one sentence ending in `(fixes #N)`, **no Co-Authored-By or any other
  trailer**, then `git push`. Pre-existing changes are left out unless MrPTowers says
  to include them; if a file contains both, ask how to handle it (stage hunks or
  include the whole file). When two fixes share a file (often
  `site/index.html`), stage by hunk (`git add -p` is interactive and unavailable;
  build a patch with `git diff` and `git apply --cached`), or if the hunks are
  intertwined, make one commit whose sentence ends `(fixes #N, fixes #M)`.
- After the push, add a closing comment to each fixed issue (what changed, how it
  was verified, the commit hash) and make sure it is closed
  (`gh issue close N` if the `fixes` keyword didn't close it).

If he says no, leave the fixed issues open, and say they are published but not
committed.

## What not to do

- Don't start a big feature (Economic organisations mode, non-state conflicts,
  timeline slider, ...) because its issue is open; those need MrPTowers's decisions
  first.
- Don't create scheduled tasks, reminders or loops, and don't let helpers.
- Don't touch the scheduled tasks' outputs except through a fix for an issue
  about them, and then start from the live copy.
- Don't close an issue on a fix you haven't verified, and don't close one just
  because it is old.
