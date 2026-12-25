# Monthly economy run (scheduled task, 15th of the month)

Goal: newest official figures in `site/data/economy.json`, `people.json` and `trade-traffic.json` (ships per day at the chokepoints, IMF PortWatch). A script does the work; you check it. No helpers and no web research. This is the data layer: never type a figure in by hand.

1. `git pull`, then `pip install openpyxl pytest` if missing.
2. Run `python3 pipelines/monthly/economy.py` in the background (about 15 minutes, most of it UN Comtrade). It downloads everything into `raw/monthly/`, builds, compares and writes `raw/monthly/economy.md`.
   - **Exit 0**: the new files are in `site/data`. Go on.
   - **Exit 1**: a source or a step failed and nothing changed. Wait 20 minutes and run it once more. If it fails again, stop: open an issue "Economy refresh <month> failed" with the last lines of the log and end the run.
   - **Exit 3**: a safety limit was passed. Copy `raw/monthly/economy.json`, `people.json` and `trade-traffic.json` into `site/data` on a branch and open a pull request (step 6b).
3. Read `raw/monthly/economy.md`. A new IMF release (April, October) changes many recent years a little; that is normal. Look at the strong changes: one country rebasing its GDP is normal, one figure off by 10 or 1,000 times is not. If something looks wrong although no limit was passed, treat it as exit 3. "Ship traffic" lists chokepoints whose traffic changed by a third or more: a war or a closure explains that, a near zero at many of them at once does not. If it says "not refreshed", the old file stays; go on with the rest.
4. The four Economy commentaries quote figures: `python3 pipelines/commentary/check_facts.py pipelines/commentary/facts/eco-*.json` prints those that no longer match `people.json`. Don't change the texts; list them in the issue.
5. Tests: start the server in `site/` (`python3 -m http.server 8765`), then `python3 -m pytest -q tests/test_imf_fetch.py tests/test_monthly.py tests/test_trade_pipeline.py`. If one fails, treat it as exit 3.
6. a) Commit `site/data/economy.json`, `people.json` and `trade-traffic.json` only, message "Refresh the economy figures for <month year>.", push to `main`. b) Pull request instead: title "Economy refresh <month year>: please check", body = the limits passed first, then `economy.md`.
7. Only after a push to `main`: copy the files that changed to the live page (see POLITICS.md, "Live page").
8. **Issue**, only if there is something for the owner: one issue "Economy refresh <month year>: for you to check", label `enhancement`, with figures in the commentary that no longer match, places or ship traffic "not refreshed" in two reports running, and sources that need the owner's browser:
   - World Inequality Database (987 MB archive) and three ILOSTAT files are not refreshed here, so `wtop1`, `itop10`, `labsh`, `union` and `barg` stay as they are. Remind the owner once a year, in the January run.
   - SIPRI's file name changes each spring (`SIPRI` in `pipelines/economy/mil_merge.py`): in the May run, look on sipri.org for the new link and name it in the issue.

General rules (credit, limits, web text) are in POLITICS.md, "Limits".
