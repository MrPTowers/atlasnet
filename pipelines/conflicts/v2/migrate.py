"""One-off (2026-12-22): split the first-generation conflicts.json into v2/entries/<id>.json, merging the entries the owner
chose and giving them clear names. Not run again: from here on the entry files are the source (see WEEKLY.md, build.py)."""
import json, os, re, subprocess
V = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(V, '../../..')
git = lambda p: json.loads(subprocess.run(['git', '-C', R, 'show', f'a5faf1f:site/data/{p}'], capture_output=True, check=True).stdout)
D, K = git('conflicts.json'), git('conflicts/control.json')
C = {c['id']: c for c in D['conflicts']}

MERGE = {
 'israel-hezbollah-war': (['israel-hezbollah-war', 'iran-israel-conflict-lebanon-front'], 'Israel–Hezbollah war (Lebanon)',
  "Israel and Hezbollah have fought across Lebanon since the March 2026 escalation, within a wider conflict that involves Iran and the United States. In June 2026 the UN Security Council met after Israel's deepest advance into Lebanon in over 20 years; UN officials said Israeli forces north of the Blue Line violate Lebanon's sovereignty and resolution 1701, and called for Hezbollah to disarm. UNICEF reports a ceasefire framework from 26 June 2026; Israeli forces were still in southern Lebanon in October."),
 'burkina-faso-insurgency': (['burkina-faso-jnim', 'burkina-faso-jihadist-insurgency-is-and-jnim'], 'Burkina Faso: jihadist insurgency',
  "Burkina Faso's transitional government and its volunteer militias are fighting JNIM, which holds or influences large rural areas, and the smaller Islamic State Sahel Province. The two jihadist groups also fight each other for territory. Estimates of who holds what differ widely; the government claims over 74 percent of the country."),
 'niger-insurgency': (['niger-islamic-state-sahel-insurgency', 'niger-jnim-insurgency-and-islamic-state-sahel-attacks'], 'Niger: jihadist insurgency',
  "Niger's government is fighting the Islamic State Sahel Province and JNIM, mainly in the western Tillabéri and Tahoua regions. In 2026 both carried out major attacks on army bases, and Niamey's airport and air base were attacked. Human Rights Watch documented killings of villagers by the Islamic State Sahel Province."),
 'nigeria-insurgency': (['nigeria-is', 'nigeria-jas-boko-haram-in-the-lake-chad-basin'], 'Nigeria: Boko Haram and ISWAP insurgency',
  "Nigeria's government, with troops from neighbouring states and support from the United States, is fighting the Islamic State West Africa Province and the rival JAS (Boko Haram) in the northeast and around Lake Chad. ISWAP raided military bases in Borno in February, March and October 2026. In May 2026 an attack attributed to JAS killed at least 23 Chadian soldiers, and Chad declared a state of emergency."),
 'cameroon-far-north-insurgency': (['cameroon-boko-haram-jas-insurgency-in-the-far-north', 'cameroon-vs-islamic-state-boko-haram-iswap-in-the-far-north'], 'Cameroon: Boko Haram insurgency in the Far North',
  "Cameroon's forces are fighting JAS (Boko Haram) and the Islamic State West Africa Province in the Far North region, with Nigeria taking part through a joint regional force. The Institute for Security Studies counts 714 attacks in 2025 and 227 in the first half of 2026 under Cameroonian commanders. A raid near Makary in September 2026 killed at least 15 people."),
 'myanmar-civil-war': (['myanmar-civil-war-nug-pslf', 'myanmar-burma-arakan-army-united-league-of-arakan', 'myanmar-kachin-independence-organisation-fighting-the-military-government', 'myanmar-burma-karen-conflict-knu-knla-vs-military', 'karenni-kayah-state-conflict-junta-vs-knpp'], 'Myanmar civil war',
  "Myanmar's military government is fighting the National Unity Government's People's Defence Forces and several ethnic armed organisations. The Arakan Army holds most of Rakhine State, and the main fronts in 2026 also include Kachin and northern Shan, Karen State and Karenni (Kayah) State. No single authoritative source on control was found."),
 'mali-war': (['mali-jnim-insurgency', 'mali-fla-azawad-conflict', 'mali-is-islamic-state-sahel-province'], 'Mali war',
  "Mali's government and Russia's Africa Corps are fighting JNIM, the Tuareg-led Azawad Liberation Front (FLA) and the Islamic State Sahel Province. JNIM and the FLA launched a joint offensive on 25 April 2026; Malian and Russian forces retook Kidal in October after the FLA withdrew. JNIM has blockaded fuel and transport around Bamako since 2025. Human rights groups report abuses by all sides."),
 'israel-syria': (['israel-syria-government-of-syria', 'golan-heights'], 'Israel–Syria (Golan Heights)',
  "Israel has held the Syrian Golan Heights since the 1967 war and applied its law there in 1981, a step the Security Council declared void in resolution 497. Since the fall of the Assad government in December 2024, Israeli forces have also stayed in and beyond the UN buffer zone and made ground incursions into southern Syria; Syria demands a full withdrawal."),
}
NAMES = {
 'israel-hamas-war-gaza': 'Israel–Palestine (Gaza and the West Bank)', 'sudan-civil-war-saf-vs-rsf': 'Sudan civil war', 'yemen-houthis-vs-government-plc-forces': 'Yemen: Houthi war',
 'dr-congo-afc-m23-conflict': 'DR Congo: M23 war', 'iran-israel-united-states-war': 'Iran war (Israel and United States)', 'ethiopia-amhara-conflict-fano': 'Ethiopia: Amhara war (Fano)',
 'somalia-al-shabaab': 'Somalia: al-Shabaab insurgency', 'pakistan-hgb-imp-ttp': 'Pakistan: Taliban insurgency (TTP)', 'balochistan-insurgency-bras': 'Pakistan: Balochistan insurgency',
 'haiti-gang-conflict-viv-ansanm': 'Haiti gang war', 'ethiopia-tigray-conflict-federal-government-vs-tplf': 'Ethiopia: Tigray war',
 'united-kingdom-and-united-states-vs-houthi-run-government-of-yemen-north-yemen': 'US and UK strikes on Houthi Yemen', 'afghanistan-pakistan-border-conflict': 'Afghanistan–Pakistan border conflict',
 'syria-military-council-for-the-liberation-of-syria-conflict': 'Syria: Military Council insurgency', 'ethiopia-oromo-liberation-army-insurgency': 'Ethiopia: Oromo insurgency (OLA)',
 'india-cpi-maoist-insurgency': 'India: Maoist (Naxalite) insurgency', 'colombia-eln-embf-farc-emc': 'Colombia: ELN and FARC dissidents', 'south-sudan-splm-a-io': 'South Sudan civil war',
 'mozambique-islamic-state-insurgency-in-cabo-delgado': 'Mozambique: Cabo Delgado insurgency', 'central-african-republic-cpc-coalition-of-patriots-for-change': 'Central African Republic: CPC rebellion',
 'syria-sdf': 'Syria: government–SDF conflict', 'cameroon-anglophone-crisis-ambazonia-insurgents': 'Cameroon: Anglophone (Ambazonia) conflict',
 'israel-and-yemen-houthi-controlled-yemen-strikes-and-missile-attacks': 'Israel–Houthi strikes', 'benin-and-burkina-faso-jnim-insurgency-in-the-north': 'Benin: jihadist insurgency in the north',
 'philippines-cpp-npa-insurgency': 'Philippines: communist insurgency (NPA)', 'iran-sistan-and-baluchestan-insurgency-jaish-al-adl': 'Iran: Baluchestan insurgency (Jaish al-Adl)',
 'dr-congo-adf-islamic-state-insurgency': 'DR Congo: ADF insurgency', 'afghanistan-national-resistance-front-insurgency': 'Afghanistan: National Resistance Front', 'somalia-islamic-state-puntland': 'Somalia: Islamic State in Puntland',
 'indonesia-opm-papua-conflict': 'Indonesia: West Papua conflict', 'india-pakistan-conflict-operation-sindoor-may-2025': 'India–Pakistan (Kashmir)', 'us-intervention-in-venezuela': 'US intervention in Venezuela',
 'islamic-state-insurgency-in-iraq': 'Iraq: Islamic State insurgency', 'togo-jnim-insurgency-in-the-north': 'Togo: jihadist insurgency in the north', 'rwanda-vs-fdlr-foca-democratic-forces-for-the-liberation-of-rwanda': 'Rwanda–FDLR conflict',
 'afghanistan-vs-islamic-state-iskp': 'Afghanistan: Islamic State (ISKP)', 'turkey-pkk': 'Turkey–PKK conflict', 'pakistan-is': 'Pakistan: Islamic State', 'mozambique-naparama': 'Mozambique: Naparama uprising', 'syria-is': 'Syria: Islamic State insurgency',
 'nigeria-ipob-esn-separatist-insurgency-in-the-south-east': 'Nigeria: Biafra separatists (IPOB)', 'philippines-dawlah-islamiyah-maute-group-islamic-state-in-mindanao': 'Philippines: Islamic State in Mindanao',
 'thailand-brn-led-insurgency-in-the-deep-south': 'Thailand: southern insurgency (BRN)', 'iran-kurdistan': 'Iran: Kurdish insurgency', 'kenya-al-shabaab': 'Kenya: al-Shabaab insurgency', 'ethiopia-benishangul-gumuz': 'Ethiopia: Benishangul-Gumuz conflict',
 'black-spark-sabotage-campaign-in-russia': 'Russia: Black Spark sabotage campaign', 'katanga-mai-mai-insurgency-dr-congo': 'DR Congo: Katanga Mai-Mai', 'unlfw-insurgency-india': 'India: northeast insurgency (UNLFW)',
 'cabinda-separatist-conflict-flec-fac': 'Angola: Cabinda separatists (FLEC)', 'yemen-stc-offensive-and-government-counter-offensive-2025-2026': 'Yemen: southern (STC) offensive',
 'abkhazia-and-south-ossetia-georgia': 'Georgia: Abkhazia and South Ossetia', 'cyprus-turkish-military-presence-in-the-north': 'Cyprus: Turkish-held north', 'transnistria-moldova': 'Moldova: Transnistria',
}
RENAME_ID = {'israel-hamas-war-gaza': 'israel-palestine'}
uniq = lambda xs: list({json.dumps(x, sort_keys=True): x for x in xs}.values())


def entry(cid, cs, name, summary):
    m = cs[0]
    drop = lambda r: r['type'] == 'battle_deaths' or 'api.unhcr.org' in r['src']
    parties = {}
    for c in cs:  # the government side keeps the first entry's wording; every armed group / opponent is listed once
        for s in c['sides'][1:]:
            for p in s['parties']:
                parties.setdefault(re.sub(r'[^a-z]', '', re.sub(r'\(.*', '', p['name']).lower())[:14], p)
    sides = json.loads(json.dumps(m['sides'])) if len(cs) == 1 else [m['sides'][0], {**m['sides'][1], 'parties': list(parties.values())}]
    ctl = next(((c['control'], K[c['id']]['areas']) for c in cs if c['id'] in K), (m['control'], []))
    ctl = {**{k: v for k, v in ctl[0].items() if k != 'shares'}, 'areas': ctl[1]}
    st = m.get('start')
    e = {'id': cid, 'aliases': [c['id'] for c in cs if c['id'] != cid], 'ucdp': [c['ucdp'] for c in cs if c['ucdp']], 'name': name, 'type': m['type'],
         'countries': list(dict.fromkeys(n for c in cs for n in c['countries'])), 'centre': m['centre'], 'start': st, 'roots': m.get('roots'), 'phase': m.get('phase'),
         'summary': summary or m['summary'], 'summarySrc': list(dict.fromkeys(u for c in cs for u in c['summarySrc'])), 'sides': sides,
         'backers': uniq([b for c in cs for b in c['backers']]), 'support': uniq([b for c in cs for b in c['support']]),
         'casualties': uniq([r for c in cs for r in c['casualties'] if not drop(r)]), 'control': ctl, 'sources': list(dict.fromkeys(u for c in cs for u in c['sources'])),
         'frozenBasis': next(({'text': c['tierBasis']['text'], 'src': c['tierBasis']['src']} for c in cs if c['tier'] == 'frozen'), None),
         'checked': '2026-12-05', 'notes': None}
    for k in ('start', 'roots', 'phase'):
        r = e[k]
        if r and 'ucdp.uu.se' in r['src'] and re.search(r'UCDP|as copied|no wire', r['label']) and not re.search(r'begins|between the two', r['label']):
            r['label'] = {'start': 'start recorded by the Uppsala conflict database', 'roots': 'first fighting recorded by the Uppsala conflict database', 'phase': r['label']}[k]
    return e


done = set()
os.makedirs(f'{V}/entries', exist_ok=True)
for cid, (ids, name, summary) in MERGE.items():
    cs = [C[i] for i in ids]; done |= set(ids)
    json.dump(entry(cid, cs, name, summary), open(f'{V}/entries/{cid}.json', 'w'), ensure_ascii=False, indent=1)
for i, c in C.items():
    if i in done: continue
    cid = RENAME_ID.get(i, i)
    json.dump(entry(cid, [c], NAMES.get(i, c['name']), None), open(f'{V}/entries/{cid}.json', 'w'), ensure_ascii=False, indent=1)


def patch(cid, fn):
    e = json.load(open(f'{V}/entries/{cid}.json')); fn(e); json.dump(e, open(f'{V}/entries/{cid}.json', 'w'), ensure_ascii=False, indent=1)


def lebanon(e):  # UCDP 14609 is Iran against Israel, fought in Lebanon: Iran joins Hezbollah's side, the US strikes Israel's
    e['sides'][1]['parties'] = [e['sides'][1]['parties'][0], {'name': 'Iran', 'n': 'Iran', 'kind': 'state', 'src': 'https://ucdp.uu.se/conflict/14609'}]
    for b in e['backers']: b['side'] = 'a'


def syria(e): e['sides'][1]['parties'] = e['sides'][1]['parties'][:1]


patch('israel-hezbollah-war', lebanon); patch('israel-syria', syria)
for i in MERGE:  # one row per backer and per figure
    def dd(e):
        e['backers'] = list({(b['n'], b['side'], b['kind']): b for b in reversed(e['backers'])}.values())[::-1]
        e['casualties'] = list({(r['type'], r['value'], r['low']): r for r in reversed(e['casualties'])}.values())[::-1]
    patch(i, dd)
print(len(os.listdir(f'{V}/entries')), 'entries', [i for i in C if i not in done and i not in NAMES], [i for i in NAMES if i not in C])
