"""Write helper job files for the politics redo (RESEARCH.md) into pipelines/politics/v2/jobs/.

python pipelines/politics/make_jobs.py [first job number]   # P00-P04 = pilot (10 varied countries), P05.. = the rest, 2 a job; embeds v2/script/chambers.json
"""
import json, pathlib, sys

R = pathlib.Path(__file__).resolve().parents[2]
NO_GOV = {'Antarctica', 'Australian Indian Ocean Territories', 'British Indian Ocean Territory',
          'French Southern Lands', 'Heard and McDonald Islands', 'South Georgia'}  # no population or government of their own
PILOT = [['South Africa', 'Japan'], ['Brazil', 'Nepal'], ['India', 'Puerto Rico'],
         ['Portugal', 'Saudi Arabia'], ['United States', 'Bolivia']]  # pilot jobs
SIZE = 2


def main():
    names = [n for n in json.load(open(R / 'site/data/country-names.json')) if n not in NO_GOV]
    terr = json.load(open(R / 'pipelines/alliances/territories.json'))
    pilot = [c for g in PILOT for c in g]
    rest = [n for n in sorted(names) if n not in pilot]
    n_jobs = -(-len(rest) // SIZE)
    groups = PILOT + [rest[i::n_jobs] for i in range(n_jobs)]  # interleaved, so every job mixes big and small
    d = R / 'pipelines/politics/v2/jobs'
    d.mkdir(parents=True, exist_ok=True)
    (R / 'pipelines/politics/v2/out').mkdir(exist_ok=True)
    sp = R / 'pipelines/politics/v2/script/chambers.json'
    script = json.load(open(sp)) if sp.exists() else {}
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0  # rewrite jobs from this number on (earlier ones may be running)
    for i, g in enumerate(groups):
        if i < start: continue
        job = f'P{i:03d}'
        rows = [{'country': c, 'territory': c in terr, **({'sovereign': terr[c]} if c in terr else {}),
                 'script': script.get(c)} for c in g]
        json.dump({'job': job, 'countries': rows}, open(d / f'{job}.json', 'w'), ensure_ascii=False, indent=1)
    print(len(names), 'countries in', len(groups), 'jobs')


if __name__ == '__main__':
    main()
