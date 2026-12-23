# How the nightly news reaches ATLAS - Red

Plan agreed with MrPTowers on 2026-12-23. Steps 1 to 4 are done; the artifact exists (address in `CLAUDE.md`).

## Decisions
- The artifact starts **private**; MrPTowers shares it later from its Share menu.
- The **nightly run writes the day itself**, right after the stories pass `merge_news.py` and are pushed to GitHub.
- Stories go **live automatically**. Mistakes are corrected afterwards.
- GitHub stays the source of truth; the database is a copy the page reads.

## How it works
1. The run builds the day, validates it, commits and pushes it (as today).
2. It writes two documents to the artifact database: `news/<date>` = that day's object from `site/data/news.json` (`date` + `stories`), and `news_meta/feed` = `{updated}` from the same file.
3. It rewrites every day in `news.json` (at most 7), not only today's, so a failed night is repaired the next evening.
4. It reads the day back and reports the story count.

The page already does its part (`liveNews` in `site/index.html`): it loads the saved `news.json`, then lets the newest 7 database days replace or add to it. If the database does not answer, the saved file is shown.

## Rules
- Only a day that passed validation and reached `main` is written. A refused or failed write is reported, never worked around.
- The run writes to `news` and `news_meta` only and never publishes page files.
- Database rules: everyone who can open the page reads; only the owner writes.
- Old days are kept (about 25 KB each, 100 MB available); the page shows the newest 7.
- Corrections: fix the day in the repo, validate, push, then write that day again.

## Steps
1. Done 2026-12-23: `tests/test_live_news_ui.py` runs `liveNews` against a stand-in database (new day, corrected day, newest 7, no answer, broken stories, empty day). It found that one broken story stopped the whole page; the page now skips broken stories (`storyOk`) and days without a usable one.
2. Done 2026-12-23: create the private artifact from `site/` (452 files, so two uploads; the limit is 512 per version) and record its address in `CLAUDE.md`. Checked 2026-12-23: 240 files are byte-identical to the rebuild in `raw/stage/` and the 211 other data files were built here, so none is an unread inherited file. `site/index.html` (it began as the upstream page) was read in full: no unexpected outside connections and no private data.
3. Done 2026-12-23: the database is declared with the rules above and holds the days in `news.json` (3 and 22 December). Checked on the live page: it reads both days and the update time from the database.
4. Done 2026-12-23: a one-time cloud run read `news_meta/feed`, wrote a test document, read it back and deleted it with the claude-artifacts MCP tools (`db_get`, `db_write`). It works.
5. `NEWS.md` ("Copy to the live page") and the nightly task's prompt have the database step since 2026-12-23. Still to do: check the first evening's result.

## Known limit
Only visitors signed in to Claude can read the database. If the page is ever opened to anyone with the link, signed-out visitors see the saved `news.json`, which would then need regular republishing.
