#!/usr/bin/env bash
# One-time test setup on a new machine or cloud chat: bash tests/setup.sh
# Python packages go to .venv (git-ignored), Chromium to Playwright's cache. On Linux without the browser's system
# libraries, --with-deps installs them (needs root, which cloud chats have).
set -e
cd "$(dirname "$0")/.."
python3 -m venv .venv
.venv/bin/pip install -q -r tests/requirements.txt
if [ "$(id -u)" = 0 ]; then .venv/bin/playwright install --with-deps chromium; else .venv/bin/playwright install chromium; fi
.venv/bin/python -c "import playwright, pytest, shapely; print('ready: bash tests/run.sh')"
