"""Check that every fact's passage is really on its page.
Usage: python3 pipelines/commentary/check_facts.py pipelines/commentary/facts/<id>.json ...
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


def main(files):
    rows = [(f, i, r) for f in files for i, r in enumerate(json.load(open(f)))]
    urls = {r['url'] for _, _, r in rows}
    with cf.ThreadPoolExecutor(8) as ex:
        got = dict(zip(urls, ex.map(page, urls)))
    bad = 0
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
