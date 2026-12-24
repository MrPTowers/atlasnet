"""Policy rates of the central banks that the BIS file lacks (issue #2), from out/*.json, for econ_build.py.

  python3 pipelines/economy/rates/merge.py [economy.json]     puts them into a published file (policy rates and their ranks, nothing else)
Order of the passes: R, S, T, then Z (checked by the main session); a later file wins, and a later `rate: null` removes an old figure
(a newer level is reported but could not be read). Every rate must pass check.py first."""
import glob, json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
UNION = {'BCEAO (West African CFA franc)': 'XOF', 'BEAC (Central African CFA franc)': 'XAF', 'ECCB (Eastern Caribbean Central Bank)': 'XCD', 'CBCS (Central Bank of Curaçao and Sint Maarten)': 'XCG'}
# BIS members of the euro area; the BIS file still carries the old national rate of late joiners
EURO = {'AUT', 'BEL', 'HRV', 'CYP', 'EST', 'FIN', 'FRA', 'DEU', 'GRC', 'IRL', 'ITA', 'LVA', 'LTU', 'LUX', 'MLT', 'NLD', 'PRT', 'SVK', 'SVN', 'ESP', 'BGR'}
ANCHOR = {'USD': 'US', 'AUD': 'AU', 'NZD': 'NZ', 'GBP': 'GB', 'DKK': 'DK', 'CHF': 'CH', 'INR': 'IN', 'ZAR': 'ZA', 'EUR': 'XM', 'ILS': 'IL', 'MAD': 'MA'}
NO_RATE = {  # reviewed: these places have no policy rate
    'Comoros': 'No policy rate: the franc is pegged to the euro', 'Belize': 'No policy rate: the dollar is pegged to the US dollar',
    'Djibouti': 'No policy rate: currency board on the US dollar', 'Brunei': 'No policy rate: the dollar is pegged to the Singapore dollar',
    'Singapore': 'No policy rate: the central bank steers the exchange rate', 'Bosnia and Herzegovina': 'No policy rate: currency board on the euro',
    'Panama': 'No policy rate: the US dollar circulates'}


def load():
    """-> (rates by country, rates by currency of a union)"""
    D = {}
    for g in 'RSTZ':
        for f in sorted(glob.glob(f'{H}/out/{g}*.json')): 
            for n, e in json.load(open(f, encoding='utf-8')).items():
                if e.get('rate') is not None or 'reported' in (e.get('note') or '') or 'report' in (e.get('note') or '') or D.get(n, {}).get('rate') is None: D[n] = e
    P = {n: {'rate': e['rate'], 'asOf': e.get('since'), 'bank': f"{e['bank']} · {e['name']}" if e.get('name') else e['bank'], 'src': e['source']} for n, e in D.items() if e.get('rate') is not None}
    P.update({n: {'rate': None, 'note': t} for n, t in NO_RATE.items()})
    return {n: p for n, p in P.items() if n not in UNION}, {UNION[n]: p for n, p in P.items() if n in UNION}


def policy(name, e, bis_entry, own):
    """The policy rate entry of country `e`: euro area, the bank's own BIS series, our research, the currency union, the currency's issuer."""
    by_name, by_cur = LOADED; cur = e['currency']
    if e['iso3'] in EURO: return {**bis_entry('XM'), 'bank': 'European Central Bank'}
    if own: return {**own, 'bank': None}
    if by_name.get(name, {}).get('rate') is not None: return dict(by_name[name])
    if cur in by_cur: return dict(by_cur[cur])
    a = ANCHOR.get(cur) and bis_entry(ANCHOR[cur])
    if a: return {**a, 'note': f"Uses the {cur}; rate shown is the issuing central bank's"}
    return dict(by_name[name]) if name in by_name else None


LOADED = load()


def main(path):
    d = json.load(open(path, encoding='utf-8')); C = d['countries']; strip = lambda p: {k: v for k, v in p.items() if k not in ('bank', 'note')}
    iss = {'US': 'United States', 'AU': 'Australia', 'NZ': 'New Zealand', 'GB': 'United Kingdom', 'DK': 'Denmark', 'CH': 'Switzerland', 'IN': 'India', 'ZA': 'South Africa', 'IL': 'Israel', 'MA': 'Morocco', 'XM': 'Germany'}
    entry = lambda a2: strip(C[iss[a2]]['policy']); n0 = sum((e.get('policy') or {}).get('rate') is not None for e in C.values())
    for n, e in C.items():
        p = e.get('policy') or {}; own = p if p.get('src') == 'BIS' and not p.get('note') and e['iso3'] not in EURO else None
        new = policy(n, e, entry, own)
        if new: e['policy'] = new
        else: e.pop('policy', None)
        (e.get('rank') or {}).pop('policy', None)
    v = sorted(((n, e['policy']['rate']) for n, e in C.items() if (e.get('policy') or {}).get('rate') is not None), key=lambda t: -t[1])
    for i, (n, _) in enumerate(v): C[n].setdefault('rank', {})['policy'] = [i + 1, len(v), None]
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('policy rates', n0, '->', len(v)); print('none:', ', '.join(n for n, e in C.items() if (e.get('policy') or {}).get('rate') is None))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, '../../../site/data/economy.json'))
