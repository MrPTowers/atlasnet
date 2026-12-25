"""Check that every fact's passage is really on its page.
Usage: python3 pipelines/commentary/check_facts.py pipelines/commentary/facts/<id>.json ...
kind 'data' = figures from site/data/people.json: `check` {country or World: figure} is compared with that file instead.
kind 'vote' = a tally from site/data/unvotes/: `check` {id, n: [yes, no, abstained, did not vote]} or {vetoes: country, from, to, title (pattern), count}.
A fact file is a list of {kind: fact|theory, claim, name, date, url, passage}. Prints one line per problem."""
import concurrent.futures as cf
import html
import json
import re
import subprocess
import sys


def norm(t):
    t = html.unescape(t)
    t = t.translate(str.maketrans({'\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"', '\u2013': '-', '\u2014': '-', '\u2011': '-', '\u00a0': ' ', '\u200b': ' '}))
    return re.sub(r'[^a-z0-9%$.,\'"-]+', ' ', t.lower()).strip()


def page(url):
    r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '30', '-w', '\n%{http_code}', url], capture_output=True)
    body, _, code = r.stdout.rpartition(b'\n')
    t = body.decode('utf8', 'ignore')
    t = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', t)
    return code.decode(), norm(re.sub(r'<[^>]+>', ' ', t))


def squash(t):
    return re.sub(r'[^a-z0-9%$]', '', t)


def vote_problem(c):
    V = getattr(vote_problem, 'v', None)
    if not V:
        m = json.load(open('site/data/unvotes/meta.json'))
        rows = [json.loads(x.rstrip().rstrip(',')) for x in open('site/data/unvotes/index.json') if len(x) > 3]
        V = vote_problem.v = ([q[0] or q[1] for q in m['members']], rows)
    names, rows = V
    if 'id' in c:
        n = next((x[9] for x in rows if x[0] == c['id']), None)
        if n != c['n']:
            return f'vote {c["id"]} is {n}, not {c["n"]}'
        m = json.load(open('site/data/unvotes/meta.json'))
        roll = next(v[c['id']] for v in (json.load(open('site/data/unvotes/' + x[0])) for x in m['chunks']) if c['id'] in v)
        for key, letter in (('no', 'N'), ('abstained', 'A')):
            who = sorted(names[i] for i, x in enumerate(roll) if x == letter)
            if key in c and who != sorted(c[key]):
                return f'vote {c["id"]}, {key}: {who}'
        return None
    # separate votes on parts of one draft count once
    k = {(x[2], x[4], x[7]) for x in rows if x[11] and c['vetoes'] in [names[i] for i in x[11]] and c.get('from', '') <= x[2] <= c.get('to', '9') and re.search(c.get('title', ''), x[7], re.I)}
    return None if len(k) == c['count'] else f'{c["vetoes"]}: {len(k)} vetoed drafts, not {c["count"]}'


def main(files):
    rows = [(f, i, r) for f in files for i, r in enumerate(json.load(open(f)))]
    bad = 0
    pp = json.load(open('site/data/people.json')) if any(r.get('kind') == 'data' for _, _, r in rows) else None
    for f, i, r in rows:
        for n, v in (r.get('check') or {}).items() if r.get('kind') == 'data' else ():
            now = pp['ind'][r['ind']].get('world', [None])[0] if n == 'World' else pp['countries'].get(n, {}).get(r['ind'], {}).get('l', [None])[0]
            if now is None or abs(now - v) > (.051 if v >= 1 else .006):
                bad += 1
                print(f'{f.split("/")[-1]} #{i}: {n} is {now} in people.json, {v} in the text')
    for f, i, r in rows:
        if r.get('kind') == 'vote' and (why := vote_problem(r['check'])):
            bad += 1
            print(f'{f.split("/")[-1]} #{i}: {why}')
    rows = [x for x in rows if x[2].get('kind') not in ('data', 'vote')]
    urls = {r['url'] for _, _, r in rows}
    with cf.ThreadPoolExecutor(8) as ex:
        got = dict(zip(urls, ex.map(page, urls)))
    for f, i, r in rows:
        code, t = got[r['url']]
        why = None
        if not all(r.get(k) for k in ('kind', 'claim', 'name', 'url', 'passage')):
            why = 'missing field'
        elif code != '200':
            why = f'HTTP {code}'
        elif len(r['passage'].split()) < 5:
            why = 'passage too short'
        elif squash(norm(r['passage'])) not in squash(t):
            why = 'passage not on page'
        if why:
            bad += 1
            print(f'{f.split("/")[-1]} #{i}: {why} | {r.get("url")}')
    print(f'{len(rows)} facts, {bad} problems')


if __name__ == '__main__':
    main(sys.argv[1:])
