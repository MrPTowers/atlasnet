"""Check the policy-rate files in out/: python3 check.py [R1 ...]. Every quote must be on its page and must contain the rate.
Words and figures are compared without case, punctuation and spacing. Prints OK / FAIL / NOPAGE per rate; exit 1 on a FAIL."""
import concurrent.futures as cf, glob, json, os, re, sys, unicodedata
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from look import text


def norm(s):
    return re.sub(r'[^0-9a-z\u0400-\u04ff\u0600-\u06ff]+', '', unicodedata.normalize('NFKD', s).lower())


def has_rate(q, r):
    nums = {float(x.replace(',', '.')) for x in re.findall(r'\d+(?:[.,]\d+)?', q)}
    return float(r) in nums


def one(a):
    job, n, e = a
    if e.get('rate') is None:
        return job, n, 'none', e.get('note', '')
    if not has_rate(e.get('quote') or '', e['rate']):
        return job, n, 'FAIL', f"rate {e['rate']} is not in the quote: {(e.get('quote') or '')[:160]}"
    t = norm(text(e['source']))
    if len(t) < 200:
        return job, n, 'NOPAGE', e['source']
    parts = [norm(p) for p in re.split(r'\.\.\.|…|\[.*?\]| / | \| ', e['quote'])]
    ok = all(p in t for p in parts if len(p) > 3)
    return job, n, 'OK' if ok else 'FAIL', f"{e['rate']} since {e.get('since')} {'' if ok else 'quote not on the page: ' + e['quote'][:160] + ' | '}{e['source']}"


if __name__ == '__main__':
    A = [(os.path.basename(f)[:-5], n, e) for f in sorted(glob.glob(H + '/out/*.json')) if len(sys.argv) < 2 or os.path.basename(f)[:-5] in sys.argv[1:]
         for n, e in json.load(open(f, encoding='utf-8')).items()]
    with cf.ThreadPoolExecutor(8) as x:
        R = list(x.map(one, A))
    for r in R:
        if r[2] != 'none': print(*r, sep=' | ')
    print({k: sum(r[2] == k for r in R) for k in ('OK', 'NOPAGE', 'FAIL', 'none')})
    sys.exit(any(r[2] == 'FAIL' for r in R))
