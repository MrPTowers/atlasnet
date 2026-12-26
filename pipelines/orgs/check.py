"""Look for every row's `quote` on its `src` page (HTML by curl, PDF by pdftotext). Prints the rows whose passage is not there.
Usage, from the repo root: python3 -m pipelines.orgs.check pipelines/orgs/out/<id>.json ..."""
import concurrent.futures as cf
import html
import json
import pathlib
import re
import subprocess
import sys
import time
import unicodedata


def squash(t):
    t = unicodedata.normalize('NFKD', html.unescape(t))
    return re.sub(r'[^\w]', '', ''.join(c for c in t if not unicodedata.combining(c))).lower()


def page(url):
    for wait in (0, 20, 45):                      # Wikipedia answers 429 when asked too fast
        time.sleep(wait)
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '40', '-w', '\n%{http_code}', url], capture_output=True)
        body, _, code = r.stdout.rpartition(b'\n')
        if code != b'429':
            break
    if body[:5] == b'%PDF-':
        return code.decode(), squash(subprocess.run(['pdftotext', '-layout', '-', '-'], input=body, capture_output=True).stdout.decode('utf8', 'ignore'))
    t = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', body.decode('utf8', 'ignore'))
    return code.decode(), squash(re.sub(r'<[^>]+>', ' ', t))


def main(files):
    rows = [(pathlib.Path(f).stem, r) for f in files for d in [json.loads(pathlib.Path(f).read_text(encoding='utf-8'))] for r in d['members'] + d.get('unmapped', []) if not d.get('table')]
    urls = sorted({r['src'] for _, r in rows})
    with cf.ThreadPoolExecutor(3) as ex:
        pages = dict(zip(urls, ex.map(page, urls)))
    bad = 0
    for g, r in rows:
        code, t = pages[r['src']]
        parts = [squash(x) for x in re.split(r'\.\.\.|…|\|', str(r.get('quote') or ''))]
        if not any(parts) or not all(p in t for p in parts):
            bad += 1
            print(f"{g} {r.get('n') or r.get('name')} {r['from']}: not on page ({code}) | {r.get('quote')!r:.140} | {r['src']}")
    print(f'{len(rows)} rows, {len(urls)} pages, {bad} not found')
    return bad


if __name__ == '__main__':
    sys.exit(bool(main(sys.argv[1:])))
