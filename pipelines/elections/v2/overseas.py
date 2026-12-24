"""Results of the eight French and Dutch overseas territories (issue #17) from the official files -> out/<ISO3>.json.

Usage: python3 pipelines/elections/v2/overseas.py <raw dir>      (downloads the files into it once)
  Guadeloupe, Martinique, French Guiana, Réunion: second round of 2021-06-27, by commune (Ministry of the Interior)
  Mayotte: departmental council, first round of 2021-06-20 by official label. First round because it is the only ballot held in all
  13 cantons (Dzaoudzi was decided in it); cantons cut Mamoudzou in three, so there is no map by commune
  Bonaire, Saba, St. Eustatius: island councils of 2023-03-15 (Kiesraad)
"""
import collections, csv, json, os, sys, urllib.request
RAW = sys.argv[1]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
DG = 'https://static.data.gouv.fr/resources/elections-'
FILES = {
    'reg.csv': DG + 'regionales-2021-resultats-du-second-tour/20210628-115640/resultats-par-commune-3-.csv',
    'regr.csv': DG + 'regionales-2021-resultats-du-second-tour/20210628-115556/reg-resultats-par-region-4-.csv',
    'can1.txt': DG + 'departementales-2021-resultats-du-1er-tour/20210622-165856/resultats-par-niveau-can-t1-france-entiere.txt',
    'er2023.csv': 'https://data.overheid.nl/sites/default/files/dataset/139bd69c-dfc7-47e3-9cfa-79d789769079/resources/Verkiezingsuitslag_ER2023.csv'}
REGIONAL = {  # region code: (iso3, country, commune prefixes, body, {list name: (party shown, short, colour)})
    '01': ('GLP', 'Guadeloupe', 'ZA', '971', 'Regional Council of Guadeloupe', {
        "Continuons d'avancer": ("Continuons d'avancer (Ary Chalus, GUSR)", 'GUSR', '#E6D27C'),
        'PEYI GWADLOUP': ('Péyi Gwadloup (Josette Borel-Lincertin, Socialist Party)', 'PS', '#F08A6C')}),
    '02': ('MTQ', 'Martinique', 'ZB', '972', 'Assembly of Martinique', {
        'ALIANS MATINIK': ('Alians Matinik (Serge Letchimy, PPM)', 'PPM', '#F08A6C'),
        'GRAN SANBLE POU MATINIK': ('Gran Sanblé pou Matinik (Alfred Marie-Jeanne, MIM)', 'MIM', '#8E5BD0'),
        'LA MARTINIQUE ENSEMBLE': ('La Martinique Ensemble (Catherine Conconne)', 'LME', '#4FB3BF'),
        'ANSANM POU PEYI NOU': ('Ansanm Pou Péyi Nou (Jean-Philippe Nilor, Péyi-A)', 'Péyi-A', '#D7263D')}),
    '03': ('GUF', 'French Guiana', 'ZC', '973', 'Assembly of French Guiana', {
        'Guyane Kontré pour avancer sans limites': ('Guyane Kontré pour avancer sans limites (Gabriel Serville)', 'GKA', '#F08A6C'),
        'Unis et engagés pour notre territoire': ('Unis et engagés pour notre territoire (Rodolphe Alexandre)', 'UE', '#4A90D9')}),
    '04': ('REU', 'Réunion', 'ZD', '974', 'Regional Council of Réunion', {
        "LISTE D'UNION AVEC HUGUETTE BELLO": ("Union list of the left (Huguette Bello)", 'Union left', '#D7263D'),
        "Objectif RE'UNION": ("Objectif Ré'union (Didier Robert)", 'Obj. Réunion', '#3F7FD0')})}
LABEL = {'DVC': 'Miscellaneous centre', 'DVD': 'Miscellaneous right', 'LR': 'The Republicans', 'DIV': 'Miscellaneous', 'DVG': 'Miscellaneous left',
         'UCG': 'Union of centre and left', 'MDM': 'Democratic Movement (MoDem)', 'UC': 'Union of the centre', 'UCD': 'Union of centre and right', 'RN': 'National Rally'}
LCOL = {'DVC': '#E6D27C', 'DVD': '#86B6E8', 'LR': '#3F7FD0', 'DIV': '#8E9AA3', 'DVG': '#F08A6C', 'UCG': '#C9A24B', 'MDM': '#FF9F1C', 'UC': '#D9C27A', 'UCD': '#7FA3C0', 'RN': '#20407E'}
ISLANDS = {'Bonaire': ('BES-BON', 'Bonaire', 'Island Council of Bonaire', {
               'DEMOKRAT': ('Bonaire Democratic Party', 'PDB', '#D7263D'), 'UPB': ('Bonaire Patriotic Union', 'UPB', '#2E8B57'), 'MPB': ("Bonaire People's Movement", 'MPB', '#F2A33A'),
               'Movementu 21': ('Movement 21', 'M21', '#4A90D9'), '1 Union pa Pueblo': ('1 Union pa Pueblo', '1 Union', '#B388EB'), 'Lijst Suzy Thode': ('Suzy Thode list', 'Thode', '#9AA3AB')}),
           'Sint Eustatius': ('BES-EUX', 'St. Eustatius', 'Island Council of Sint Eustatius', {
               'PLP': ('Progressive Labour Party', 'PLP', '#D7263D'), 'Democratic Party of Sint Eustatius': ('Democratic Party', 'DP', '#4A90D9'), 'CDA': ('Christian Democratic Appeal', 'CDA', '#2E8B57')}),
           'Saba': ('BES-SAB', 'Saba', 'Island Council of Saba', {
               "Windward Islands People's Movement (WIPM)": ("Windward Islands People's Movement", 'WIPM', '#4A90D9'), 'Party for Progress Equality Prosperity (PEP)': ('Party for Progress, Equality and Prosperity', 'PEP', '#F2A33A'),
               'Saba Carin People Party': ('Saba Carin People Party', 'SCPP', '#B388EB')})}


def rows(name, **kw):
    f = os.path.join(RAW, name)
    if not os.path.exists(f): os.makedirs(RAW, exist_ok=True); urllib.request.urlretrieve(FILES[name], f)
    return csv.reader(open(f, encoding=kw.pop('encoding', 'utf-8-sig'), newline=''), **kw)


def dicts(name, **kw):
    r = rows(name, **kw); h = next(r)
    return (dict(zip(h, x)) for x in r)


def res(votes, names):
    n = sum(votes.values()); return [{'short': s, 'pct': round(100 * v / n, 2), 'votes': v} for s, v in sorted(votes.items(), key=lambda t: -t[1])]


def national(votes, names):
    return [{'party': names[r['short']][0], **r, 'color': names[r['short']][1]} for r in res(votes, names)]


def save(iso, country, e, reason):
    json.dump({'iso3': iso, 'country': country, 'legislative': e, 'presidential': None, 'presidential_reason': reason, 'changes': [], 'checked': '2026-12-24'},
              open(f'{OUT}/{iso}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(iso, sum(p['votes'] for p in e['national']), [(p['short'], p['pct']) for p in e['national']], len(e['regions']), 'regions')


def main():
    com = collections.defaultdict(lambda: collections.defaultdict(dict)); tot = collections.defaultdict(dict)
    for r in dicts('reg.csv'):
        if r['region_code'] in REGIONAL and r['num_tour'] == '2': com[r['region_code']][r['commune_code']][r['liste_nom']] = (int(r['liste_score_voix']), int(r['exprimes_nb']))
    for r in dicts('regr.csv'):
        if r['region_code'] in REGIONAL and r['tour'] == '2': tot[r['region_code']][r['liste_nom']] = (int(r['liste_score_voix']), int(r['exprimes_nb']), 100 - float(r['abstention_pourc']))
    for code, (iso, country, z, dep, body, L) in REGIONAL.items():
        assert set(tot[code]) == set(L), set(tot[code]) ^ set(L)
        short = {n: v[1] for n, v in L.items()}; names = {v[1]: (v[0], v[2]) for v in L.values()}; regions = {}; summed = collections.Counter()
        for c, ls in sorted(com[code].items()):
            v = {short[n]: x for n, (x, _) in ls.items()}; valid = {y for _, y in ls.values()}
            assert c.startswith(z) and valid == {sum(v.values())}, (c, ls)
            regions[dep + c[len(z) + (len(c) - len(z) - 2):]] = {'total': sum(v.values()), 'results': res(v, names)}; summed.update(v)
        nat = {short[n]: x for n, (x, _, _) in tot[code].items()}
        assert nat == dict(summed), (iso, nat, summed)  # communes add up to the region
        t = next(iter(tot[code].values()))[2]
        save(iso, country, {'name': f'2021 {country} regional election' if iso in ('GLP', 'REU') else f'2021 {country} territorial election', 'date': '2021-06-27', 'round': 'second round', 'body': body, 'vote': 'list votes, second round; by commune',
             'certified': '2021-06-28, Ministry of the Interior, results of the second round', 'turnout': round(t, 2), 'national': national(nat, names), 'regions': regions, 'sourceType': 'official',
             'sources': [FILES['reg.csv'], FILES['regr.csv']], 'notes': 'Built by overseas.py from the ministry\'s files; the communes add up to the region.'}, 'votes in the French presidential election, not one of its own')
    v = collections.Counter(); n = 0; r = rows('can1.txt', encoding='latin-1', delimiter=';'); next(r)
    for x in r:
        if x[0] != 'ZM': continue
        n += 1; valid = int(x[15]); s = 0
        for i in range(18, len(x) - 5, 7):
            if not x[i + 1].strip(): break
            k = x[i + 2].replace('BC-', ''); v[k] += int(x[i + 3]); s += int(x[i + 3])
        assert s == valid, (x[3], s, valid)
    assert n == 13, n
    save('MYT', 'Mayotte', {'name': '2021 Mayotte departmental election', 'date': '2021-06-20', 'round': 'first round (second round 2021-06-27)', 'body': 'Departmental Council of Mayotte', 'vote': 'votes for candidate pairs in the 13 cantons, first round, summed by official label',
         'certified': '2021-06-22, Ministry of the Interior, results of the first round', 'national': national(dict(v), {k: (LABEL[k], LCOL[k]) for k in v}), 'regions': {}, 'sourceType': 'official', 'sources': [FILES['can1.txt']],
         'notes': 'The labels are the ones the ministry gave the candidates, not always their party.'}, 'votes in the French presidential election, not one of its own')
    got = collections.defaultdict(dict)
    for x in dicts('er2023.csv', delimiter=';'):
        if not x['KandidaatNummer'] and x['Regio'] in ISLANDS and x['VeldType'] in ('AantalGeldigeStemmen', 'LijstAantalStemmen'): got[x['Regio']][x['LijstNaam']] = int(x['Waarde'])
    for isl, (iso, country, body, L) in ISLANDS.items():
        g = got[isl]; valid = g.pop(''); assert set(g) == set(L), (g, L)
        votes = {L[k][1]: x for k, x in g.items()}; names = {a[1]: (a[0], a[2]) for a in L.values()}; rest = valid - sum(votes.values())
        if rest: votes['Others'] = rest; names['Others'] = ('Others', '#5B636B')
        save(iso, country, {'name': f'2023 {country} island council election', 'date': '2023-03-15', 'body': body, 'vote': 'list votes', 'certified': '2023, published by the Electoral Council of the Netherlands (Kiesraad)', 'national': national(votes, names),
             'regions': {}, 'sourceType': 'official', 'sources': [FILES['er2023.csv']], 'notes': f'{rest} of {valid} valid votes belong to a list the official file leaves out; shown as Others.' if rest else 'The lists add up to the valid votes.'}, 'no head of government elected by the people')


if __name__ == '__main__':
    main()
