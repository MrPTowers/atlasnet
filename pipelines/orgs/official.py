"""IMF, World Bank and WTO from their own tables -> out/imf.json, wb.json, wto.json (same format as the helpers' files).
Usage, from the repo root: python3 -m pipelines.orgs.official [--keep]     --keep uses the files already in raw/orgs/ (needs pdftotext)

IMF   members and dates: chronological list; quotas and credit outstanding: Fund Accounts dataset (IMF.STA:FA, monthly).
      Voting power is worked out from the quotas: one vote per 100,000 SDR plus basic votes, 5.502% of all votes shared equally (Articles, XII section 5).
WB    members and dates: member list; voting power: IBRD voting table (PDF, dated inside).
WTO   members, observers and dates: the data file behind its members map."""
import datetime
import html
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / 'pipelines/orgs'
RAW = ROOT / 'raw/orgs'
IMF_LIST = 'https://www.imf.org/external/np/sec/memdir/memdate.htm'
IMF_ART = 'https://www.imf.org/external/pubs/ft/aa/index.htm'
IMF_FA = 'https://api.imf.org/external/sdmx/2.1/data/IMF.STA,FA/.IMFQ_XDR+CLIMF_USD.M?startPeriod='
IMF_FA_PAGE = 'https://data.imf.org/en/datasets/IMF.STA:FA'
WB_LIST = 'https://www.worldbank.org/en/about/leadership/members'
WB_VOTES = 'https://thedocs.worldbank.org/en/doc/a16374a6cee037e274c5e932bf9f88c6-0330032021/original/IBRDCountryVotingTable.pdf'
WTO_LIST = 'https://www.wto.org/english/thewto_e/whatis_e/tif_e/org6_e.htm'
WTO_DATA = 'https://www.wto.org/library/groupings/country_data.js'
BASIC = 0.05502
MON = {m: i for i, m in enumerate('jan feb mar apr may jun jul aug sep oct nov dec'.split(), 1)}
YUGO = ['Bosnia and Herzegovina', 'Croatia', 'Kosovo', 'Montenegro', 'North Macedonia', 'Serbia', 'Slovenia']
CZSK = ['Czechia', 'Slovakia']
# names in the lists -> names on our map (only where they differ after cleaning)
AKA = json.loads((HERE / 'aka.json').read_text(encoding='utf-8'))
TODAY = datetime.date.today().isoformat()


def get(name, url, keep):
    p = RAW / name
    if not (keep and p.exists()):
        RAW.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(['curl', '-sfL', '--compressed', '--max-time', '90', '-o', str(p), url])
        if r.returncode:
            sys.exit(f'{url}: not downloaded')
    return p


def text(p):
    t = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', p.read_text(encoding='utf8', errors='ignore'))
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


def day(s):
    m = re.match(r'(\w{3})\w*\.? (\d+), (\d{4})', s)
    return f'{m[3]}-{MON[m[1].lower()]:02}-{int(m[2]):02}'


def name(s, names):
    s = re.sub(r'\s+', ' ', re.sub(r'(?<![\w])\d+(,\s*\d+)*(?=\s|$)', '', s)).strip(' ,*')
    s = re.sub(r'\s*\([^)]*\)', '', s)                               # former or short name in brackets
    if s.isupper():
        low = s.lower()
        s = next((x for x in (*AKA, *names) if x.lower() == low), s)
    s = AKA.get(s, s)
    if s not in names:                                               # "Bahamas, The", "Egypt, Arab Republic of"
        c = s.split(',')[0]
        s = next((x for x in names if x.lower() == c.lower()), s)
    if s not in names:
        sys.exit(f'unknown name: {s!r} (add it to aka.json)')
    return s


def row(n, a, src, b=None, status='member', note=None, as_=None):
    return {'n': n, 'status': status, 'from': a, 'to': b, **({'as': as_} if as_ else {}), 'note': note, 'src': src, 'wiki': False}


def imf(names, iso, keep):
    t = text(get('imf-members.html', IMF_LIST, keep))
    t = t[t.index('Effective Date of Membership') + 28:t.index('1 "Original members"')]
    M = []
    for who, when in re.findall(r'\s*(.+?)\s+\(?((?:January|February|March|April|May|June|July|August|September|October|November|December) \d+, \d{4})\)?', t):
        if re.match(r'[\d\s]*\(', who):   # a membership that ended: handled from the footnotes
            continue
        M.append(row(name(who, names), day(when), IMF_LIST))
    S = IMF_LIST
    M += [row(n, '1945-12-27', S, '1954-12-31', as_='Czechoslovakia', note='Czechoslovakia left the Fund at the end of 1954.') for n in CZSK]
    M += [row(n, '1990-09-20', S, '1993-01-01', as_='Czechoslovakia', note='Czechoslovakia was readmitted in 1990; both successor states followed on 1 January 1993.') for n in CZSK]
    M += [row(n, '1945-12-27', S, '1992-12-14', as_='Yugoslavia', note='Yugoslavia ceased to be a member on 14 December 1992.') for n in YUGO]
    M += [row('Poland', '1946-01-10', S, '1950-03-14', note='Withdrew in March 1950; readmitted in 1986.'),
          row('Cuba', '1946-03-14', S, '1964-04-02', note='Withdrew from the Fund.'),
          row('Indonesia', '1954-04-15', S, '1965-08-17', note='Withdrew in August 1965; readmitted in 1967.')]
    M.append(row('Yemen', '1969-09-29', S, '1990-05-22', note='Through South Yemen (1969) and the Yemen Arab Republic (1970); the united Republic of Yemen took over both memberships in 1990.'))
    # quotas and credit
    since = f'{datetime.date.today().year - 1}-07'
    x = get('imf-fa.xml', IMF_FA + since, keep).read_text(encoding='utf8')
    Q, C, when = {}, {}, ''
    for a, b in re.findall(r'<Series ([^>]*)>(.*?)</Series>', x, re.S):
        a = dict(re.findall(r'(\w+)="([^"]*)"', a))
        o = re.findall(r'TIME_PERIOD="([^"]+)"[^>]*?OBS_VALUE="([^"]+)"', b)
        n = iso.get({'KOS': 'XKX', 'XKX': 'XKX'}.get(a['COUNTRY'], a['COUNTRY']))
        if not o or not n:
            if len(a['COUNTRY']) == 3 and a['COUNTRY'].isalpha():
                print('IMF code without a place:', a['COUNTRY'], o[-1:])
            continue
        when = max(when, o[-1][0])
        (Q if a['INDICATOR'] == 'IMFQ_XDR' else C)[n] = (o[-1][0], float(o[-1][1]))
    now = {r['n'] for r in M if r['to'] is None}
    if set(Q) != now:
        print('IMF: quota but no member', sorted(set(Q) - now), '| member but no quota', sorted(now - set(Q)))
    old = [n for n, v in {**Q, **C}.items() if v[0] != when]
    if old:
        print('IMF: older month for', old)
    qv = {n: v[1] / 1e5 for n, v in Q.items()}
    total = sum(qv.values()) / (1 - BASIC)
    each = total * BASIC / len(now)
    asof = when.replace('-M', '-')
    return {'id': 'imf', 'founded': '1945-12-27', 'ended': None, 'hq': 'Washington',
            'purpose': 'Lends to member states that run short of foreign currency, on conditions agreed with their governments, and reviews every member’s economic policy. Votes follow each member’s quota, the money it pays in.',
            'purposeSrc': 'https://www.imf.org/external/pubs/ft/aa/index.htm', 'predecessor': None, 'predecessorSrc': None, 'statusDefs': {}, 'members': M, 'unmapped': [],
            'votes': {'asOf': asof, 'src': IMF_FA_PAGE, 'what': 'voting power', 'note': 'Worked out from the quotas by the rule in the IMF’s Articles: one vote per 100,000 SDR of quota, plus basic votes shared equally.', 'noteSrc': IMF_ART,
                      'rows': {n: round((v + each) / total * 100, 3) for n, v in sorted(qv.items())}},
            'credit': {'asOf': asof, 'src': IMF_FA_PAGE, 'what': 'owed to the IMF, US$', 'rows': {n: round(v[1]) for n, v in sorted(C.items()) if v[1] >= 1e5}},
            'officialCount': 191, 'officialCountSrc': IMF_LIST, 'sources': [IMF_LIST, IMF_FA_PAGE, IMF_ART], 'changes': ['built by official.py'],
            'gaps': 'The IMF’s table of voting power is not readable by script, so the shares are worked out from its quota data. That data has no quota for Liechtenstein (member since 2024).', 'checked': TODAY, 'table': True}


def wb(names, keep):
    t = text(get('wb-members.html', WB_LIST, keep))
    i = t.index('189 countries')
    t = t[i:t.index('Last Updated', i)].split('Date of Membership', 2)[2]
    M = [row(name(re.sub(r'\s*,\s*', ', ', w).strip(' ,'), names), day(d), WB_LIST) for w, d in re.findall(r'\s*(.+?)\s*,\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w*\.? \d+, \d{4})', t)]
    p = get('wb-votes.pdf', WB_VOTES, keep)
    v = subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True).stdout
    V = {}
    for w, pc in re.findall(r'^([A-Z][^\n]*?)\s{2,}[\d,.]+\s+[\d.]+\s+[\d,]+\s+([\d.]+)\s*$', v, re.M):
        if w != 'TOTAL':
            V[name(w, names)] = float(pc)
    asof = re.search(r'Data as of:\s*(\w+ \d+, \d{4})', v)[1]
    now = {r['n'] for r in M}
    if set(V) != now:
        print('World Bank: votes but no member', sorted(set(V) - now), '| member but no votes', sorted(now - set(V)))
    return {'id': 'wb', 'founded': '1945-12-27', 'ended': None, 'hq': 'Washington',
            'purpose': 'Lends to governments for projects and economic programmes. The figures are for its main lending arm, the International Bank for Reconstruction and Development, where votes follow the shares each member holds.',
            'purposeSrc': WB_LIST, 'predecessor': None, 'predecessorSrc': None, 'statusDefs': {}, 'members': M, 'unmapped': [],
            'votes': {'asOf': day(asof), 'src': WB_VOTES, 'what': 'voting power', 'rows': dict(sorted(V.items()))},
            'officialCount': 189, 'officialCountSrc': WB_LIST, 'sources': [WB_LIST, WB_VOTES], 'changes': ['built by official.py'],
            'gaps': 'The Bank lists present members with the date of their present membership only: earlier memberships that ended (Cuba, Czechoslovakia, Yugoslavia, Indonesia and Poland before their return) are not shown.', 'checked': TODAY, 'table': True}


def wto(names, iso, keep):
    t = get('wto-data.js', WTO_DATA, keep).read_text(encoding='utf8', errors='ignore')
    M, eu, out = [], 0, []
    for b in re.findall(r'\{([^{}]*)\}', t):
        r = dict(re.findall(r'(\w+)\s*:\s*"([^"]*)"', b))
        d = lambda k: r.get(k, '')[:10].replace('.', '-') or None   # noqa: E731
        n = iso.get(r['code'])
        if r['code'] == 'EEC':
            eu = 1
        elif not n:
            print('WTO code without a place:', r['code'], r['mbrstatus'])
        elif r['mbrstatus'] == 'MBR':
            M.append(row(n, d('joindate'), WTO_LIST))
        elif r['mbrstatus'] == 'OBS':
            s = d('startdate')
            M.append(row(n, max(s or '', '1995-01-01'), WTO_LIST, status='observer', note=('Applying to join; the working party on its accession was set up on this date.' if s >= '1995' else f'Applying to join; its working party goes back to {s[:4]}, under GATT, the agreement the WTO replaced.') if s else 'Observer; the WTO’s list gives no date, so it is shown from the start.'))
        else:
            out.append(n)
    if not any(m['n'] == 'Vatican' for m in M):
        M.append(row('Vatican', '1995-01-01', WTO_LIST, status='observer', note='Observer that does not have to negotiate membership; the WTO’s list gives no date, so it is shown from the start.'))
    print('WTO: neither member nor observer:', out, '| EU', eu)
    return {'id': 'wto', 'founded': '1995-01-01', 'ended': None, 'hq': 'Geneva',
            'purpose': 'Sets the rules for trade between its members and settles their trade disputes. Every member has one vote, and decisions are normally taken by consensus.',
            'purposeSrc': 'https://www.wto.org/english/thewto_e/whatis_e/tif_e/org1_e.htm', 'predecessor': 'General Agreement on Tariffs and Trade (GATT, 1948)', 'predecessorSrc': 'https://www.wto.org/english/thewto_e/gattmem_e.htm',
            'statusDefs': {'observer': {'text': 'Attends meetings without a vote. Apart from the Holy See, observers are expected to start negotiating membership within five years.', 'src': WTO_LIST}},
            'members': M, 'unmapped': [], 'officialCount': 166 - eu, 'officialCountSrc': WTO_LIST, 'sources': [WTO_LIST, WTO_DATA], 'changes': ['built by official.py'],
            'gaps': 'The WTO counts 166 members; one of them is the European Union, which is not a country and not counted here.', 'checked': TODAY, 'table': True}


if __name__ == '__main__':
    keep = '--keep' in sys.argv
    names = set((ROOT / 'pipelines/alliances/country_names.txt').read_text(encoding='utf-8').split('\n')) - {''}
    iso = {}
    for f in json.loads((ROOT / 'site/data/countries.json').read_text(encoding='utf-8'))['features']:
        p = f['properties']
        for k in ('iso3', 'iso', 'a3', 'i'):
            if p.get(k):
                iso[p[k]] = p['n']
    for n, e in json.loads((ROOT / 'site/data/economy.json').read_text(encoding='utf-8'))['countries'].items():
        iso.setdefault(e.get('iso3'), n)
    iso.update(TUV='Tuvalu', ROM='Romania', CHT='Taiwan', VAT='Vatican')
    for d in (imf(names, iso, keep), wb(names, keep), wto(names, iso, keep)):
        now = {r['n'] for r in d['members'] if r['to'] is None and r['status'] == 'member'}
        print(d['id'], len(now), 'members now, stated', d['officialCount'], '| rows', len(d['members']), '| votes', round(sum((d.get('votes') or {'rows': {}})['rows'].values()), 2))
        (HERE / 'out' / f"{d['id']}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
