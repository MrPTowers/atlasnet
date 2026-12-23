"""One-off (2026-12-22), run after apply.py: the owner's colour and start decisions (DECISIONS.md) and the West Bank figures."""
import json, os
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = {i['id']: i for j in ('F1', 'F2', 'F3') if os.path.exists(f'{V}/fix/{j}.out.json') for i in json.load(open(f'{V}/fix/{j}.out.json'))['items']}
doc = lambda s: f'https://documents.un.org/api/symbol/access?s={s}&l=en&t=pdf'


def edit(i, fn):
    p = f'{V}/entries/{i}.json'; e = json.load(open(p)); fn(e)
    for u in [s.get('basisSrc') for s in e['sides']] + [r['src'] for r in e['casualties']] + e['summarySrc'] + [(e[k] or {}).get('src') for k in ('start', 'phase', 'roots')]:
        if u and u not in e['sources']: e['sources'].append(u)
    json.dump(e, open(p, 'w'), ensure_ascii=False, indent=1)


def colour(e, red, text, src, other):
    for s in e['sides']:
        s.update(role='red', basis=text, basisSrc=src) if s['id'] == red else s.update(role='blue', basis=other, basisSrc=src)


row = lambda r: {'type': r['type'], 'value': r['value'], 'low': None, 'high': None, 'period': r['period'], 'asOf': r['asOf'], 'srcName': r['srcName'], 'src': r['src']}


def palestine(e):
    x = F['israel-palestine']
    colour(e, 'a', "The World Court found on 19 July 2024 that Israel's continued presence in the Occupied Palestinian Territory is unlawful; the General Assembly demanded that it end (ES-10/24, repeated on 1 December 2026 in 81/16)",
           x['finding']['src'], 'The territory the ruling says is occupied is Palestinian')
    e['start'], e['phase'], e['roots'] = x['roots'], x['phase'], None
    e['type'] = 'occupation'
    e['sides'][0]['parties'][0]['name'] = 'Israel'
    e['sides'][1]['parties'] = [{'name': n, 'n': None, 'kind': 'armed group', 'src': 'https://ucdp.uu.se/conflict/234'} for n in ('Hamas', 'Palestinian Islamic Jihad', 'Popular Resistance Committees', 'Palestinian Mujahideen Movement')]
    e['summary'] = ("Israel has occupied the West Bank, East Jerusalem and Gaza since 1967. In Gaza, a US-mediated ceasefire with Hamas and allied groups has been nominally in place since October 2025, but Israeli strikes continue. "
                    "In the West Bank, Israeli military operations, settler violence and demolitions keep killing and displacing Palestinians, and three northern refugee camps have been largely emptied since early 2025.")
    e['summarySrc'] = [x['westbank']['summarySrc'], x['start']['src']] + [u for u in e['summarySrc'] if u not in (x['westbank']['summarySrc'], x['start']['src'])]
    wb = [row(r) for r in x['westbank']['casualties']]
    wb[0]['period'] = 'West Bank, 1 January to 17 December 2026 (Palestinians killed by Israeli forces or settlers)'
    wb[1]['period'] = 'West Bank, 2026 so far (by demolitions only)'
    wb[2]['period'] = 'West Bank, since January 2025 (more than; from three northern camps and surroundings)'
    gz = [row(r) for r in x['gaza']['casualties']]
    gz[0]['period'] = 'Gaza, Palestinians killed since 7 October 2023'
    gz[1]['period'] = 'Gaza, people living in displacement sites (about)'
    old = e['casualties']
    for r in old:
        if not r['period'].startswith('Gaza'): r['period'] = 'Gaza, ' + r['period']
    e['casualties'] = [gz[0]] + old + [wb[0], gz[1], wb[2], wb[1]]
    if not any('PS-WBK' in (a.get('regions') or []) for a in e['control']['areas']):
        e['control']['areas'].append({'side': 'a', 'kind': 'held', 'regions': ['PS-WBK'], 'src': doc('A/RES/81/16')})
    e['notes'] = x['notes']


def syria(e):
    x = F['israel-syria']
    colour(e, 'a', 'Security Council resolution 497 (1981) calls Israel the occupying Power in the Syrian Golan and demands that it rescind the annexation; the General Assembly demanded withdrawal again on 1 December 2026 (81/17). No UN text was found on the land taken since December 2024',
           x['finding']['src'], 'The Golan is Syrian territory under resolution 497')
    e['sides'][0]['parties'][0]['name'] = 'Israel'; e['sides'][1]['parties'][0]['name'] = 'Syria'
    if 'Israel' not in e['countries']: e['countries'].append('Israel')
    e['summary'], e['summarySrc'] = x['summary'], [x['summarySrc'], x['finding']['latestSrc']]
    e['frozenBasis'] = {'text': 'The UN force on the Golan (UNDOF) was extended to 30 June 2027 by Security Council resolution 2842 on 17 December 2026.', 'src': x['undof']['src']}
    e['notes'] = x['notes']


def lebanon(e):
    x = F['israel-hezbollah-war']
    colour(e, 'a', 'Security Council resolution 2790 (August 2025) calls on Israel by name to withdraw its forces north of the Blue Line. It came before the March 2026 escalation',
           x['finding']['src'], "The territory Israel is told to leave is Lebanese. Resolution 1701, which it demands be carried out in full, also requires armed groups in Lebanon to disarm")
    e['casualties'] = [r for r in e['casualties'] if r['value'] != 3213]
    e['notes'] = x['notes']


def cyprus(e):
    x = F['cyprus-turkish-military-presence-in-the-north']
    colour(e, 'b', "General Assembly resolution 37/253 (1983) demands the withdrawal of all occupation forces from Cyprus, and Security Council resolution 550 (1984) speaks of its occupied part. Neither names Turkey, whose forces hold the north",
           x['finding']['src'], 'The territory resolution 37/253 says is occupied is Cypriot')
    e['backers'] = [b for b in e['backers'] if b['n'] != 'Turkey']; e['notes'] = x['notes']


def moldova(e):
    x = F['transnistria-moldova']
    colour(e, 'b', 'General Assembly resolution 72/282 (2018) urges Russia by name to withdraw its forces unconditionally. It does not use the words occupation or aggression', x['finding']['src'], "The forces are in Moldova without its consent, resolution 72/282 says")
    e['notes'] = x['notes']


def sahara(e):
    x = F['western-sahara']
    colour(e, 'a', 'General Assembly resolutions 34/37 (1979) and 35/19 (1980) urge Morocco to end its occupation of Western Sahara. Later UN texts do not use the word', x['finding']['src'], 'The territory resolution 34/37 says is occupied is Western Sahara')
    e['start'], e['phase'], e['roots'] = x['roots'], x['start'], None
    e['summary'], e['summarySrc'] = x['summary'], [x['summarySrc'], x['roots']['src']]; e['notes'] = x['notes']


def congo(e):
    x = F['dr-congo-afc-m23-conflict']
    e['sides'][1].update(basis='Armed group fighting the government that holds DR Congo\'s UN seat (A/80/547). Security Council resolution 2808 (2025) also demands that Rwanda stop supporting M23 and withdraw its forces', basisSrc=x['finding']['src'])
    if not any(b['n'] == 'Rwanda' for b in e['backers']):
        e['backers'].append({'n': 'Rwanda', 'side': 'b', 'kind': 'troops', 'from': None, 'to': None, 'src': x['rwanda']['src']})
    e['notes'] = x['notes']


def car(e):
    e['name'] = 'Central African Republic civil war'
    P = 'https://www.ecoi.net/en/file/local/2054767/S_2021_569_E.pdf'
    for p in e['sides'][1]['parties']: p['src'] = P if '-F' not in p['name'] else f"https://ucdp.uu.se/conflict/{e['ucdp'][0]}"
    e['summary'] = ("Rebel coalitions have fought the government of the Central African Republic since the Séléka offensive of December 2012. In December 2020 the most powerful armed groups formed the Coalition of Patriots for Change (CPC), with former president François Bozizé, and tried to take the capital; "
                    "the army pushed them back with Russian support. Fighting slowed in 2025 after ceasefire deals with some groups, but sporadic attacks on civilians continued.")
    e['summarySrc'] = ['https://www.hrw.org/world-report/2026/country-chapters/central-african-republic', P, e['start']['src']]
    e['sources'] = [u for u in e['sources'] if 'wikipedia' not in u]


def wiki(e): e['sources'] = [u for u in e['sources'] if 'wikipedia' not in u]


if __name__ == '__main__':
    for i, fn in {'israel-palestine': palestine, 'israel-syria': syria, 'israel-hezbollah-war': lebanon, 'cyprus-turkish-military-presence-in-the-north': cyprus, 'transnistria-moldova': moldova,
                  'western-sahara': sahara, 'dr-congo-afc-m23-conflict': congo, 'central-african-republic-cpc-coalition-of-patriots-for-change': car, 'mali-war': wiki, 'ethiopia-benishangul-gumuz': wiki,
                  'ethiopia-tigray-conflict-federal-government-vs-tplf': wiki}.items():
        edit(i, fn)
    print('owner decisions applied')


def f3():
    G = lambda i: F[i]
    def iran(e):
        x = G('iran-israel-united-states-war'); e['summary'], e['summarySrc'], e['notes'] = x['summary'], [x['summarySrc']], x['notes']
    def houthi_us(e):
        crs = 'https://www.congress.gov/crs_external_products/IF/HTML/IF12581.html'
        e['stopped'] = {'date': '2025-05', 'text': 'US–Houthi truce brokered by Oman, still holding in July 2026', 'src': crs}
        e['summary'] = ("US and British forces began air strikes on the Houthis in Yemen in January 2024, after Houthi attacks on shipping in the Red Sea. The US widened its bombing in March 2025, and a truce brokered by Oman ended it in May 2025. "
                        "The Houthis' war with the Yemeni government and Saudi Arabia has its own entry.")
        e['summarySrc'] = [crs, G(e['id'])['start']['src']]; e['notes'] = G(e['id'])['notes']
    def india(e):
        e['stopped'] = {'date': '2025-05-10', 'text': 'ceasefire between India and Pakistan', 'src': G(e['id'])['start']['src']}; e['notes'] = G(e['id'])['notes']
    def israel_houthi(e):
        crs = 'https://www.congress.gov/crs_external_products/IF/HTML/IF12581.html'
        e['summary'] = ("The Houthis have fired missiles and drones at Israel since October 2023, after the war in Gaza began, and Israel has struck Houthi-held Yemen. Attacks paused after the Gaza ceasefire of October 2025 and resumed on 28 March 2026.")
        e['summarySrc'] = [crs, G(e['id'])['start']['src']]; e['notes'] = G(e['id'])['notes']
    def afpak(e):
        fr = 'https://www.france24.com/en/middle-east/20261209-afghanistan-launches-retaliatory-strikes-on-pakistan-as-conflict-intensifies'
        e['summary'] = ("Afghan and Pakistani forces have fought across their border since October 2025, with ceasefires that did not last. Pakistan says it targets militants sheltering in Afghanistan. Both sides carried out air strikes on 7 and 8 December 2026, and the UN counts over 500 civilians killed from October 2025 to September 2026.")
        e['summarySrc'] = [fr]; e['notes'] = G(e['id'])['notes']
    def cambodia(e):
        cg, icj = 'https://www.ecoi.net/en/file/local/2145939/359-cambodia-thailand-thaw.pdf', 'https://www.icj-cij.org/case/151'
        for s in e['sides']:
            thai = s['parties'][0]['n'] == 'Thailand'
            s.update(role='red' if thai else 'blue', editorial=True, basisSrc=cg,
                     basis="Thailand walked away from the peace accord, bombed deep inside Cambodia and holds Cambodian land. No UN or court text decides this; the full argument is in the commentary below" if thai else "The land held and most of the homes emptied are Cambodian")
        e['summary'] = ("Thailand and Cambodia fought over their undemarcated border in July and December 2025, killing at least 150 people and displacing about a million. A ceasefire has held since 27 December 2025, but Thai troops remain in contested areas and patches of Cambodian territory, and more than 20,000 Cambodians could not return home. "
                        "The World Court ruled in 1962 and 2013 that the area of the Preah Vihear temple is Cambodian.")
        e['summarySrc'] = [cg, icj]; e['notes'] = G(e['id'])['notes']
    for i, fn in {'iran-israel-united-states-war': iran, 'united-kingdom-and-united-states-vs-houthi-run-government-of-yemen-north-yemen': houthi_us, 'india-pakistan-conflict-operation-sindoor-may-2025': india,
                  'israel-and-yemen-houthi-controlled-yemen-strikes-and-missile-attacks': israel_houthi, 'afghanistan-pakistan-border-conflict': afpak, 'cambodia-thailand-border-conflict': cambodia}.items():
        edit(i, fn)


if __name__ == '__main__':
    f3()
