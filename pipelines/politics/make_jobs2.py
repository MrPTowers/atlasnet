"""Second-pass jobs: one per 2 countries that have follow-up items or fixable checker flags.

Issues = lines of v2/followup.md naming the country (incl. the Decisions section)
+ check_out.py flags other than "position null" (academic/Wikipedia positions are settled).
Writes v2/jobs2/R###.json: {"job", "countries": [{"country", "current": <first-pass record>, "issues": [...]}]}.
Helpers write v2/out/R###.json (sorts after P*, so it wins in build_v2.py).
"""
import glob, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(ROOT, 'v2')
rows = {}
for f in sorted(glob.glob(os.path.join(V, 'out', 'P*.json'))):
    for c in json.load(open(f)): rows[c['country']] = (c, f)
fu = open(os.path.join(V, 'followup.md')).read().splitlines()
dec = fu[fu.index('## Decisions (MrPTowers, 2026-12-21)') + 1:]
# targeted pass (decided 2026-12-21): only actionable items
ACT = re.compile(r'conflict|\bvs\.?\b|confirm|verif|check|certif|judg|infer|sums?\b|add(s)? to|double|wrong|emptied|refill|renamed|reported|unconfirmed|impeach|dead|relieved|reconcile|replace|\bfix|DECISION|differs|stale|acting|merged|out of date|predate|duplicate', re.I)
FLAG = re.compile(r'different sides|ruling missing|headOfState missing|system missing|add to|no date', re.I)
SEG = re.compile(r"(?:(?<=^)|(?<=[.;:] ))(?:DECISION |DECIDED )?[A-Z][^.;:()]{1,40}? \((?:P|R)\d{3}")
def split(l):
    st = [m.start() for m in SEG.finditer(l)]
    if not st or st[0] != 0: st = [0] + st
    return [l[a:b].strip() for a, b in zip(st, st[1:] + [len(l)])]
issues = {}
for n, (c, f) in rows.items():
    pat = re.compile(r'(?<![A-Za-z])' + re.escape(n) + r'(?![A-Za-z])')
    its = []
    for l in fu:
        if not l.startswith('- ') or l in dec or not pat.search(l): continue
        segs = split(l.lstrip('- ').strip())
        mine = [t for t in segs if pat.match(t.removeprefix('DECISION ').removeprefix('DECIDED '))]
        its += mine if mine else ([] if len(segs) > 1 else segs)
    its += ['DECIDED: ' + l.lstrip('- ').strip() for l in dec if pat.search(l)]
    out = subprocess.run([sys.executable, os.path.join(ROOT, 'check_out.py'), f], capture_output=True, text=True).stdout
    cur = None; fl = []
    for l in out.splitlines():
        if not l.startswith('    '): cur = l.split(':')[0]; continue
        if cur == n and 'position null' not in l: fl.append('checker: ' + l.strip())
    its = [i for i in its if i.startswith('DECIDED') or ACT.search(i)]
    fl = [i for i in fl if FLAG.search(i)]
    if its or fl: issues[n] = its + fl
if 'ALL: compare every system value with its source\'s wording' in open(os.path.join(V, 'followup.md')).read():
    pass  # handled in the prompt for every job
names = sorted(issues)
for i in range(0, len(names), 2):
    job = f'R{i // 2:03d}'
    json.dump({'job': job, 'countries': [{'country': n, 'current': rows[n][0], 'issues': issues[n]} for n in names[i:i + 2]]},
              open(os.path.join(V, 'jobs2', job + '.json'), 'w'), ensure_ascii=False, indent=1)
print(len(names), 'countries,', (len(names) + 1) // 2, 'jobs;', sum(len(v) for v in issues.values()), 'issues')
