"""Flag gaps in a politics helper output file (RESEARCH.md schema).

python pipelines/politics/check_out.py pipelines/politics/v2/out/P02.json [more files]
Exit code 1 when anything is flagged. Used by helpers before they finish and by the orchestrator to pick follow-up jobs.
"""
import json, re, sys

SIDES = {'gov', 'support', 'opp', 'none'}
POS = {'far-left', 'left', 'centre-left', 'centre', 'centre-right', 'right', 'far-right', 'big-tent', None}
NONPARTY = re.compile(r"^\s*(independents?\s*($|\(|-|,)|independent (politicians?|senators group|and political committees)|vacan|appointed|non-?partisan|others?\b|speaker|unaffiliated|non-?inscrit|crossbench|bishop|nominated|ex officio|statutory|(swains island )?delegate|indirectly elected|life members?|common roll|village representatives|attorney general|clerk|nmps?\b|nominated members?|non-?affiliated|non-?attached|local interests|non-commercial|employers|employees|farmers, crafts|mixed group|((government|opposition|pro-government|pro-opposition|nonpartisan|canadian) )?senators|government representative|paramount chiefs?|party-list|list of|administrative meeting|traditional|chiefs?\b|people.s representatives|nobles.? representatives|opposition$|\w+ ministry$|ceann comhairle|independent group$|inds\.|.*defence force$|army representatives|lords spiritual|lord speaker|indigenous (seats|representatives|peoples)|.*council of chiefs|persons with disabilities|presidential appointees|designated by|elected by universities)|specially.elected|president of \w+$|\(speaker\)|#independents", re.I)
ROLES = ['Foreign affairs', 'Defence', 'Finance', 'Interior', 'Labour', 'Health', 'Environment']
URL = re.compile(r'https?://\S+$')


def check_country(c):
    f = []
    n = c.get('country')
    for k in ('system', 'ruling'):
        v = c.get(k) or {}
        if not isinstance(v, dict) or not v.get('value'): f.append(f'{k} missing')
        elif not URL.match(v.get('source') or ''): f.append(f'{k} has no source')
    L = c.get('leaders') or {}
    for k in ('headOfState', 'headOfGovernment'):
        v = L.get(k)
        if v and v.get('name') and not URL.match(v.get('source') or ''): f.append(f'{k} has no source')
    if not (L.get('headOfState') or {}).get('name'): f.append('headOfState missing')
    chs = c.get('chambers')
    if chs is None: f.append('chambers missing (use [] and explain in notes)')
    elif not chs and 'chamber' not in (c.get('notes') or '').lower() and 'legislat' not in (c.get('notes') or '').lower():
        f.append('no chambers and notes do not say why')
    types = [ch.get('type') for ch in chs or []]
    if 'lower' in types and 'upper' not in types: f.append('lower chamber without an upper one: bicameral?')
    if 'upper' in types and 'lower' not in types: f.append('upper chamber without a lower one')
    for ch in chs or []:
        cn = ch.get('name')
        ps = ch.get('parties') or []
        if ch.get('type') not in ('lower', 'upper', 'unicameral'): f.append(f'{cn}: bad type {ch.get("type")}')
        if not URL.match(ch.get('source') or ''): f.append(f'{cn}: no source')
        if ch.get('sourceType') not in ('official', 'wikipedia', 'other'): f.append(f'{cn}: sourceType missing (official, wikipedia or other)')
        if not ch.get('asOf'): f.append(f'{cn}: asOf missing')
        try: s = sum(int(p.get('seats') or 0) for p in ps)
        except (TypeError, ValueError): s = None; f.append(f'{cn}: non-numeric seats')
        if s is not None and s != ch.get('total'): f.append(f'{cn}: seats add to {s}, total {ch.get("total")}')
        for p in ps:
            pn = p.get('name') or '?'
            party = not NONPARTY.search(pn)
            sd = p.get('side')
            if sd not in SIDES: f.append(f'{cn} / {pn}: side {sd!r}')
            elif party and sd == 'none' and (p.get('seats') or 0) > 0: f.append(f'{cn} / {pn}: party with side none')
            elif sd != 'none' and not URL.match(p.get('sideSource') or ''): f.append(f'{cn} / {pn}: no sideSource')
            if p.get('position') not in POS: f.append(f'{cn} / {pn}: bad position {p.get("position")!r}')
            elif party and p.get('position') is None and (p.get('seats') or 0) > 0: f.append(f'{cn} / {pn}: position null')
            elif p.get('position') and not URL.match(p.get('positionSource') or ''): f.append(f'{cn} / {pn}: no positionSource')
    cab = c.get('cabinet') or []
    if [x.get('role') for x in cab] != ROLES: f.append('cabinet roles not the 7 in order')
    for x in cab:
        nm = x.get('name')
        if nm and re.search(r'[()\[\]]', nm): f.append(f'cabinet {x.get("role")}: brackets in name (use note)')
        if nm and not URL.match(x.get('source') or ''): f.append(f'cabinet {x.get("role")}: no source')
    empty = [x.get('role') for x in cab if not x.get('name')]
    if len(empty) > 2: f.append(f'cabinet: {len(empty)} of 7 posts empty ({", ".join(empty)}): research them (one minister page each)')
    sides = {}
    for ch in chs or []:
        for p in ch.get('parties') or []:
            if p.get('side') in ('gov', 'opp', 'support') and not NONPARTY.search(p.get('name') or ''): sides.setdefault(p.get('name'), []).append((p['side'], bool(URL.match(p.get('sideSource') or ''))))
    for pn, v in sides.items():
        # a party may differ by chamber when each side is sourced (decided 2026-12-21)
        if len({s for s, _ in v}) > 1 and not all(ok for _, ok in v): f.append(f'{pn}: different sides in different chambers {sorted({s for s, _ in v})} without a source for each')
    E = c.get('elections') or {}
    if not (E.get('next') or {}).get('date') and not re.search(r'no (national )?election|not held|no elections', (c.get('notes') or '') + str(E), re.I):
        f.append('election next: no date (use the legal deadline from the constitution or term length if none is set)')
    for k in ('last', 'next'):
        v = E.get(k) or {}
        if v.get('date') and not URL.match(v.get('source') or ''): f.append(f'election {k}: no source')
        if v.get('date') and not re.fullmatch(r'\d{4}(-\d{2}(-\d{2})?)?', str(v['date'])): f.append(f'election {k}: bad date {v["date"]}')
    return n, f


def main(paths):
    bad = 0
    for p in paths:
        try: data = json.load(open(p))
        except Exception as e: print(f'{p}: does not parse: {e}'); bad += 1; continue
        for c in data:
            n, f = check_country(c)
            if f:
                bad += 1
                print(f'{n}: {len(f)} flags')
                for x in f[:40]: print('   ', x)
                if len(f) > 40: print(f'    ... {len(f) - 40} more')
    print('OK' if not bad else f'{bad} countries flagged')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
