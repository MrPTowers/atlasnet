#!/usr/bin/env bash
# Runs test parts side by side, each in its own process, with a server for site/ on :8765 (started if none runs).
#   bash tests/run.sh "test_monthly" "test_calendar_ui real and 0" ...    file name without .py, then an optional -k expression
#   bash tests/run.sh quick                                               every suite that needs no browser
# At most 3 browser parts at once; a part stops after LIMIT seconds (default 170). Logs: tests/shots/log/. Exit 1 if a part fails.
cd "$(dirname "$0")/.." || exit 1
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
[ "$1" = quick ] && set -- test_monthly test_imf_fetch test_mil_merge test_calendar_status test_news_pipeline test_alliances_pipeline test_arms_pipeline test_conflicts_pipeline test_conflicts_v2_pipeline test_trade_pipeline test_sanctions_pipeline test_unvotes_pipeline test_orgs_pipeline
"$PY" -c 'import pytest' 2>/dev/null || { echo 'pytest is missing: run bash tests/setup.sh first'; exit 1; }
[ $# -gt 0 ] || { sed -n 2,5p "$0"; exit 1; }
D=tests/shots/log; mkdir -p "$D"
if ! curl -s -o /dev/null -m 3 http://localhost:8765/index.html; then
  python3 -m http.server 8765 --directory site </dev/null >/dev/null 2>&1 & SRV=$!
  trap 'kill $SRV' EXIT; sleep 1
fi
one() {
  local n=$1 f=${2%% *} k=${2#* }; [ "$k" = "$2" ] && k=
  timeout "${LIMIT:-170}" "$PY" -m pytest -q -p no:cacheprovider "tests/$f.py" ${k:+-k "$k"} >"$D/$n.log" 2>&1; echo $? >"$D/$n.exit"
}
i=0; for a in "$@"; do i=$((i+1)); while [ "$(jobs -rp | wc -l)" -ge $((SRV ? 4 : 3)) ]; do sleep .3; done; one $i "$a" & P+=($!); done
wait "${P[@]}"; bad=0; i=0
for a in "$@"; do i=$((i+1)); c=$(cat "$D/$i.exit"); [ "$c" = 0 ] || bad=1
  echo "== $a: $([ "$c" = 124 ] && echo "TIME LIMIT (split it or raise LIMIT)" || grep -E "passed|failed|error" "$D/$i.log" | tail -1)"; grep -E "^(E  |FAILED|ERROR)" "$D/$i.log" | head -12; done
exit $bad
