"""Orchestrator corrections to the territory files v2/out/U000.json and U001.json (2026-12-24): plain English names, no
invented values. Idempotent. Usage: python3 pipelines/politics/fix_terr.py"""
import json, os
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'v2', 'out')
FR = 'Overseas department and region of France'
ONE = 'Overseas department and region of France with a single territorial assembly'
SYS = {'Guadeloupe': FR, 'Réunion': FR, 'Mayotte': FR, 'Martinique': ONE, 'French Guiana': ONE,
       'Bonaire': 'Special municipality (public body) of the Netherlands', 'Saba': 'Special municipality (public body) of the Netherlands', 'St. Eustatius': 'Special municipality (public body) of the Netherlands'}
CH = {'Conseil régional de la Guadeloupe': 'Regional Council of Guadeloupe', 'Assemblée de Martinique': 'Assembly of Martinique', 'Assemblée de Guyane': 'Assembly of French Guiana', 'Conseil régional de La Réunion': 'Regional Council of Réunion'}
RUL = {'Guadeloupe': "The list of former president Ary Chalus (GUSR and allies), 33 of 41 seats; interim president since December 2026", 'Martinique': 'Alians Matinik (Martinican Progressive Party), 26 of 51 seats',
       'French Guiana': 'Left majority around Péyi Guyane, 35 of 55 seats', 'Réunion': 'Left majority led by Pour La Réunion, 29 of 45 seats'}
PN = {'Guadeloupe unie, solidaire et responsable': ('United, Solidary and Responsible Guadeloupe', 'GUSR'), 'Fédération guadeloupéenne du Parti socialiste (Péyi Gwadloup)': ('Socialist Party (Péyi Gwadloup)', 'PS'),
      'Parti progressiste martiniquais (Alians Matinik)': ('Martinican Progressive Party (Alians Matinik)', 'PPM'), 'Mouvement indépendantiste martiniquais (Gran Sanblé Pou Matinik)': ('Martinican Independence Movement (Gran Sanblé)', 'MIM')}
SYS_P = json.load(open(os.path.join(O, '..', '..', '..', '..', 'site/data/politics.json')))['countries']
POS = {p['short']: p for h in SYS_P['France']['chambers'] for p in h['parties'] if p.get('position')}
MY = 'https://fr.wikipedia.org/wiki/Conseil_d%C3%A9partemental_de_Mayotte'
W23 = 'https://en.wikipedia.org/wiki/2023_Dutch_island_council_elections'
LABEL = {'DVD': 'Miscellaneous right', 'LR': 'The Republicans', 'DIVERS CENTRE': 'Miscellaneous centre', 'NÉMA': 'NÉMA', 'MDM': 'Mahoran Departmentalist Movement', 'MCN': 'MCN', 'DIVERS': 'Others',
         'UPB': 'Bonaire Patriotic Union', 'PDB': 'Bonaire Democratic Party', 'MPB': "Bonaire People's Movement", 'M21': 'Movement 21', 'WIPM': "Windward Islands People's Movement", 'PEP': 'Party for Progress, Equality and Prosperity', 'PLP': 'Progressive Labour Party', 'DP': 'Democratic Party'}

W = 'https://en.wikipedia.org/wiki/'
WPOS = {  # the position in the party article's infobox, read 2026-12-24 (#17); where it gives none, or a range, the gap stays
    'Martinican Independence Movement (Gran Sanblé)': ('left', W + 'Martinican_Independence_Movement'), 'Péyi-A (Ansanm Pou Péyi Nou)': ('left', W + 'P%C3%A9yi-A'),
    'Guiana Rally': ('centre', W + 'Guiana_Rally'), 'Pour La Réunion': ('left', W + 'Pour_La_R%C3%A9union'), 'Communist Party of Réunion': ('left', W + 'Communist_Party_of_R%C3%A9union'),
    'Bonaire Patriotic Union': ('centre', W + 'Bonaire_Patriotic_Union'), 'Bonaire Democratic Party': ('centre-left', W + 'Bonaire_Democratic_Party'),
    "Windward Islands People's Movement": ('centre-right', W + 'Windward_Islands_People%27s_Movement'), 'Progressive Labour Party': ('centre-left', W + 'Progressive_Labour_Party_(Sint_Eustatius)')}


def fix_more(c):
    n = c['country']; E = c['elections']['next']
    if n == 'Mayotte':
        c['chambers'][0]['name'] = 'Departmental Council of Mayotte'; c['leaders']['headOfState']['title'] = 'President of the French Republic'
        c['leaders']['headOfGovernment']['title'] = 'President of the Departmental Council'
        c['ruling']['value'] = 'Right and centre majority of Ben Issa Ousseni (The Republicans), 18 of 26 seats'
        E.update(date='2028', what='First election of the new Assembly of Mayotte, which replaces the departmental council', source=MY)
    if n == 'Martinique': c['leaders']['headOfGovernment']['title'] = 'President of the Executive Council'
    if n == 'Bonaire':
        c['chambers'][0]['name'] = 'Island Council of Bonaire'; c['leaders']['headOfGovernment']['title'] = 'Island Governor, appointed by the crown'
        c['ruling']['value'] = "Coalition without a majority: the Bonaire Patriotic Union withdrew its support on 23 December 2026"
    if n == 'Saba':  # Bruce Zagers: WIPM's list leader in 2023 (W23) and commissioner in office (Saba News)
        c['leaders']['headOfGovernment']['title'] = 'Island Governor, appointed by the crown'
        c['ruling'] = {'value': "Windward Islands People's Movement, 3 of 5 seats, with commissioners Bruce Zagers and Eviton Heyliger", 'source': W23}
        for q in c['chambers'][0]['parties']: q['side'], q['sideSource'] = ('gov' if q['short'] == 'WIPM' else 'opp'), W23
    if n == 'St. Eustatius':
        c['ruling'] = {'value': None, 'source': None}; c['leaders']['headOfGovernment'].update(title='Island Governor, appointed by the crown', name='Alida Francis', source='https://www.statiagovernment.com/governance/executive-council/island-governor')
        # the two commissioners in office; which parties back them was not found, so `ruling` names no coalition
        c['ruling'] = {'value': 'Executive Council of the Island Governor and commissioners Reuben Merkman and Rechelline Leerdam', 'source': 'https://www.statiagovernment.com/governance/executive-council/members-of-executive-council'}
    if n in ('Bonaire', 'Saba', 'St. Eustatius'): E.update(date='2027-03-17', what='Island council election', source='https://www.kiesraad.nl/verkiezingen/eilandsraden')
    for v in c['leaders'].values():
        if v and v.get('name', '') and v['name'].startswith('King '): v['name'] = v['name'][5:]
    for h in c['chambers']:
        for q in h['parties']:
            if n in ('Mayotte', 'Bonaire', 'Saba', 'St. Eustatius') and q['short'] in LABEL:
                q['name'] = LABEL[q['short']] + (' (opposition)' if q['side'] == 'opp' and sum(x['short'] == q['short'] for x in h['parties']) > 1 else '')
            if q['name'] in WPOS and not q.get('position'): q['position'], q['positionSource'] = WPOS[q['name']]
            k = {'The Republicans': 'LR', 'Socialist Party': 'SOC', 'Socialist Party (Péyi Gwadloup)': 'SOC', 'La France Insoumise': 'LFI', 'Union of Democrats and Independents': 'UC'}.get(q['name'].replace(' (opposition)', ''))
            if k in POS and not q.get('position'): q['position'], q['positionSource'] = POS[k]['position'], POS[k].get('positionSource')
            for a, b in (('Miscellaneous left', 'centre-left'), ('Miscellaneous right', 'centre-right'), ('Miscellaneous centre', 'centre')):
                if q['name'].startswith(a) and not q.get('position'): q['position'], q['positionSource'] = b, h['source']  # the ballot label itself


for f in ('U000', 'U001'):
    p = f'{O}/{f}.json'
    if not os.path.exists(p): continue
    D = json.load(open(p, encoding='utf-8'))
    for c in D:
        n = c['country']
        if n in SYS: c['system']['value'] = SYS[n]
        if n in RUL: c['ruling']['value'] = RUL[n]
        for h in c['chambers']:
            h['name'] = CH.get(h['name'], h['name'])
            for q in h['parties']:
                if q['name'] in PN: q['name'], q['short'] = PN[q['name']]
        fix_more(c)
    json.dump(D, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
