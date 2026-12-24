"""Orchestrator corrections after the second pass (decisions of 2026-12-21).

Reads the latest record per country from v2/out/ (P*, R*, T*; later wins),
applies the fixes below and writes v2/out/Z000.json, which build_v2.py reads
last. Each fix says why in the country's notes.

usage: python3 pipelines/politics/fix_review.py
"""
import glob, json, os

V = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v2')
rows = {}
for f in sorted(glob.glob(os.path.join(V, 'out', '[A-Y]*.json'))):
    for c in json.load(open(f)):
        rows[c['country']] = c
out = {}


def rec(n):
    out[n] = out.get(n) or json.loads(json.dumps(rows[n]))
    return out[n]


def note(c, s):
    c['notes'] = (c.get('notes') or '').rstrip() + ' Orchestrator review (2026-12-21): ' + s


def parties(c):
    for ch in c.get('chambers') or []:
        for p in ch.get('parties') or []:
            yield ch, p


# CAR: the 2021 parties were defaulted to opp with no per-party source (rule: null).
c = rec('Central African Republic')
for ch, p in parties(c):
    if p.get('side') == 'opp':
        p['side'], p['sideSource'] = None, None
note(c, 'opposition sides removed from the 2021 parties: no source states them (they had been set by default).')

# Ethiopia: EZEMA's side came from its leader holding a cabinet post (not a stated side).
c = rec('Ethiopia')
for ch, p in parties(c):
    if p.get('name') == 'Ethiopian Citizens for Social Justice':
        p['side'], p['sideSource'] = None, None
note(c, "EZEMA side removed: it rested on a cabinet post, not on a source stating the party's side.")

# Mexico: Wikipedia lists one no-party senator under each side; name the rows apart.
c = rec('Mexico')
for ch, p in parties(c):
    if p.get('name') == 'No party' and p.get('side') in ('gov', 'opp'):
        p['name'] = p['short'] = 'No party (' + ('government' if p['side'] == 'gov' else 'opposition') + ')'
note(c, "the Senate's two no-party rows are named by the side Wikipedia lists each under.")

# Hong Kong and Macao: pro-Beijing camps = support in both, independents in the camp too (owner).
for n in ('Hong Kong', 'Macao'):
    c = rec(n)
    for ch, p in parties(c):
        if p.get('side') in ('gov', 'support'):
            p['side'] = 'support'
    note(c, "pro-Beijing camp shown as support (owner's decision: the executive is not party-based), camp independents included.")

# North Macedonia: the added independent counts in Wikipedia's opposition heading (owner).
c = rec('North Macedonia')
for ch, p in parties(c):
    if p.get('name') == 'Independent' and p.get('seats') == 1:
        p['side'] = 'opp'
        p['sideSource'] = 'https://en.wikipedia.org/wiki/Assembly_of_North_Macedonia'
note(c, "the one added independent is opposition (owner's decision; Wikipedia's opposition heading total of 46 includes it).")

# Romania: names as on the government's own minister list (official wins over Wikipedia).
c = rec('Romania')
GOV = {'Foreign affairs': ('Sebastian-Dănuț Neculăescu', 'Minister of Foreign Affairs'),
       'Labour': ('Petre-Florin Manole', 'Minister of Labour, Family, Youth and Social Solidarity'),
       'Health': ('Alexandru-Florin Rogobete', 'Minister of Health'),
       'Defence': ('Ștefan-Radu Oprea', 'Minister of National Defence'),
       'Finance': ('Alexandru Nazare', 'Minister of Finance'),
       'Environment': ('Natalia-Elena Intotero', 'Minister of Environment, Waters and Forests')}
for x in c.get('cabinet') or []:
    if x.get('role') in GOV:
        x['name'], x['note'] = GOV[x['role']]
        x['source'] = 'https://gov.ro/en'
note(c, 'ministers checked against the gov.ro/en minister list (read 2026-12-21): Foreign, Defence, Finance, Labour, Health and Environment use its spelling; Interior (Marian Neacșu) is not on that list and stays from Wikipedia.')

# Montserrat: the 2 ex officio members (Attorney General, Financial Secretary) were dropped by a helper.
c = rec('Montserrat')
ch = c['chambers'][0]
if not any('fficio' in (p.get('name') or '') for p in ch['parties']):
    ch['parties'].append({'name': 'Ex officio member', 'short': 'Ex-officio', 'seats': 2, 'position': None, 'positionSource': None,
                          'side': None, 'sideSource': None})
    ch['total'] = 11
note(c, 'the 2 ex officio members restored (Wikipedia infobox "Others"); the chamber has 9 elected + 2 ex officio = 11 seats.')

# Gabon: National Assembly from the official assemblee-nationale.ga home page (owner's decision, 2026-12-21).
c = rec('Gabon')
ch = [x for x in c['chambers'] if 'Assembly' in x['name']][0]
old = {p['name']: p for p in ch['parties']}
src = 'https://www.assemblee-nationale.ga/'
def row(name, short, seats, keep=None):
    k = old.get(keep) or {}
    return {'name': name, 'short': short, 'seats': seats, 'position': k.get('position'), 'positionSource': k.get('positionSource'),
            'side': k.get('side'), 'sideSource': k.get('sideSource')}
ch['parties'] = [row('Democratic Union of Builders', 'UDB', 102, 'Democratic Union of Builders'),
                 row('Gabonese Democratic Party', 'PDG', 16, 'Gabonese Democratic Party'),
                 row('National Union', 'UN', 4, 'National Union'),
                 row('SDG', 'SDG', 2), row('RPM', 'RPM', 2), row('FDS', 'FDS', 1), row('RNR', 'RNR', 1),
                 row('BDC', 'BDC', 1), row('UPNR', 'UPNR', 1), row('Independents', 'Ind.', 10),
                 row('Not listed on the official page', 'Not listed', 5)]
ch['source'], ch['sourceType'] = src, 'official'
note(c, 'National Assembly seats from the official assemblee-nationale.ga home page (UDB 102, PDG 16, UN 4, SDG 2, RPM 2, FDS 1, RNR 1, BDC 1, UPNR 1, Ind. 10 = 140; owner chose the official figures over Wikipedia\'s 145-seat split). The page gives abbreviations only, so the smaller parties are shown as written there. The 5 seats it does not list (of 145) are one "Not listed" row. Sides: UDB, PDG and UN keep the sides Wikipedia states for them; the others are blank (no source states them).')

# Malaysia: BN withdrew support on 21 Dec 2026 (owner: BN and UMNO = opposition once news confirms; confirmed).
c = rec('Malaysia')
JP = 'https://www.thejakartapost.com/world/2026/12/21/barisan-nasional-coalition-withdraws-support-for-pm-anwar-ministers-to-resign'
for ch, p in parties(c):
    nm = p.get('name') or ''
    if nm.startswith('United Malay') or nm == 'Parti Bersatu Rakyat Sabah':
        p['side'], p['sideSource'] = 'opp', JP
c['ruling'] = {'value': 'Pakatan Harapan-led government (Anwar Ibrahim) with GPS, GRS and others; Barisan Nasional withdrew its support on 21 Dec 2026', 'source': JP}
note(c, "UMNO and PBRS (Barisan Nasional members) set to opposition: BN withdrew support for the government on 21 Dec 2026 (Jakarta Post, Straits Times); owner's decision for UMNO, whose ministers' status was still contradictory in the 22 Dec reports.")

# Croatia (2026-12-24): the Homeland Movement left the government and split: three of its MPs and three independents joined the
# majority (77 of 151), the other five are in opposition.
c = rec('Croatia')
EI = 'https://eurointegration.com.ua/eng/news/2026/12/23/7252736'
for ch in c['chambers']:
    new = []
    for p in ch['parties']:
        if p['short'] == 'DP':
            new += [{**p, 'name': p['name'] + ' (MPs who joined the majority)', 'seats': 3, 'side': 'support', 'sideSource': EI}, {**p, 'seats': p['seats'] - 3}]
        else:
            if p['short'] == 'Independent' and p.get('side') == 'opp': p['side'], p['sideSource'] = 'support', EI
            new.append(p)
    ch['parties'] = new
c['ruling'] = {'value': 'HDZ government (Plenković III), supported by HSLS, HNS–HSS, Nezavisni–HSU, Drito, independents and three MPs from the Homeland Movement, which left the government in December 2026', 'source': EI}
note(c, 'after the Homeland Movement left the government, three of its MPs and three independents joined the majority: 77 of 151 seats (European Pravda, 23 December 2026).')

# wiki_sync (2026-12-21): parties with no side where the chamber's Wikipedia infobox puts them under a
# government / supported-by / opposition heading get that side (the agreed Wikipedia fallback).
# Skipped: owner decisions to keep a party blank, and non-party rows.
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_out import NONPARTY
KEEP_BLANK = {'Lesotho', 'Senegal', 'Uzbekistan'}
WS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wiki_sync', 'report.json')
filled = {}
for w in (json.load(open(WS))['chambers'] if os.path.exists(WS) else []):
    n = w['country']
    if n in KEEP_BLANK or n not in rows:
        continue
    for r in w.get('rows') or []:
        if r.get('atlas_side') in (None, 'none') and r.get('wiki_side') in ('gov', 'opp', 'support') and not NONPARTY.search(r.get('party') or ''):
            c = rec(n)
            for ch, p in parties(c):
                if ch.get('name') == w['chamber'] and p.get('name') == r['party'] and p.get('side') in (None, 'none'):
                    p['side'], p['sideSource'] = r['wiki_side'], w['url']
                    filled.setdefault(n, []).append(f"{r['party']} = {r['wiki_side']} (heading \"{r.get('wiki_head')}\")")
for n, l in filled.items():
    note(rec(n), 'sides filled from the Wikipedia infobox headings (wiki_sync): ' + '; '.join(l) + '.')

json.dump(list(out.values()), open(os.path.join(V, 'out', 'Z000.json'), 'w'), ensure_ascii=False, indent=1)
print('wrote', len(out), 'countries to v2/out/Z000.json:', ', '.join(out))
