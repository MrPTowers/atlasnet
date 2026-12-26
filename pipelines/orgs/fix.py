"""Corrections to the helpers' files (out/<id>.json), applied by build.py: FIX[id] = {drop: [(name, from)], set: {(name, from): {...}}, add: [rows], meta: {...}}.
Reasons are the comments; rules are in DECISIONS.md (the organisation's own list decides, exits count from the legal date)."""
W = 'https://en.wikipedia.org/wiki/'


def row(n, a, src, quote, b=None, status='member', note=None, **k):
    return {'n': n, 'status': status, 'from': a, 'to': b, **k, 'note': note, 'quote': quote, 'src': src, 'wiki': 'wikipedia.org' in src}


CARI = W + 'Member_states_of_the_Caribbean_Community'
BEAC = W + 'Bank_of_Central_African_States'
ECO = W + 'Economic_Community_of_West_African_States'
MERC, ENL = W + 'Mercosur', W + 'Enlargement_of_Mercosur'
OPEC = W + 'OPEC'
EAC = W + 'East_African_Community'
TFEU = 'https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:12016E355'
ECB = 'https://www.ecb.europa.eu/euro/intro/html/index.en.html'
T355 = 'shall apply to Guadeloupe, French Guiana, Martinique, Mayotte, Réunion'
CUSMA = 'https://www.international.gc.ca/trade-commerce/trade-agreements-accords-commerciaux/agr-acc/cusma-aceum/text-texte/01.aspx?lang=eng'
AU = 'https://au.int/sites/default/files/treaties/36437-sl-AGREEMENT_ESTABLISHING_THE_AFRICAN_CONTINENTAL_FREE_TRADE_AREA_1.pdf'
EIA = 'https://www.eia.gov/international/analysis/country/AGO'
OVER = ('Guadeloupe', 'French Guiana', 'Martinique', 'Réunion')
BEACQ = 'On 22 November 1972 , the five countries gathered in Brazzaville'
NAFTA = 'Part of the free trade area since NAFTA (1994), which the USMCA replaced on 1 July 2020.'

BM, B18 = W + 'Member_states_of_BRICS', W + '18th_BRICS_summit'
G8 = W + 'G8'
COM = W + 'Comecon'
END = '1991-06-28'
YU = ('Bosnia and Herzegovina', 'Croatia', 'Kosovo', 'Montenegro', 'North Macedonia', 'Serbia', 'Slovenia')
SU = ('Armenia', 'Azerbaijan', 'Belarus', 'Estonia', 'Georgia', 'Kazakhstan', 'Kyrgyzstan', 'Latvia', 'Lithuania', 'Moldova', 'Russia', 'Tajikistan', 'Turkmenistan', 'Ukraine', 'Uzbekistan')
P25 = 'Belarus, Bolivia, Cuba, Kazakhstan, Malaysia, Nigeria, Thailand, Uganda and Uzbekistan became the first BRICS partner countries in January 2025'

FIX = {
    # owner rule: BRICS' own list and the 2026 chair decide, so Saudi Arabia is in, with a note
    'brics': {'add': [row('Saudi Arabia', '2024-01-01', B18, 'By 2026, official BRICS and Indian government sources listed eleven members',
                          note='Invited from 1 January 2024. BRICS and its 2026 chair, India, list it as a member, but the Saudi government has not confirmed that it joined.')],
              'set': {('South Africa', '2011-04-14'): {'note': None}, **{(n, '2024-01-01'): {'note': None} for n in ('Egypt', 'Ethiopia', 'Iran', 'United Arab Emirates')},
                      ('Indonesia', '2025'): {'from': '2025-01-06', 'note': None, 'src': BM, 'quote': 'Prabowo Subianto 6 January 2025', 'wiki': True},
                      **{(n, '2025'): {'from': '2025-01' if n == 'Nigeria' else '2025-01-01', 'note': None, 'src': BM, 'quote': P25, 'wiki': True} for n in ('Belarus', 'Bolivia', 'Kazakhstan', 'Cuba', 'Nigeria', 'Malaysia', 'Thailand', 'Uganda', 'Uzbekistan')},
                      ('Vietnam', '2025'): {'from': '2025-06-13', 'note': None, 'src': BM, 'quote': 'Vietnam was formally admitted on 13 June 2025', 'wiki': True}},
              'meta': {'officialCount': 11, 'officialCountSrc': B18, 'predecessor': None, 'statusDefs': {'partner': {'text': 'Partner country: takes part in some meetings, without the say of a full member. The category exists since 2025.', 'src': BM}},
                       'gaps': 'Argentina was invited for 2024 and declined. The official BRICS sites did not open, so the declarations are read from the University of Toronto’s copies.'}},
    'g7': {'set': {('Russia', '1998-05'): {'to': '2014-03', 'note': 'Took part from 1998; the group was then called the G8.'},
                   ('Russia', '2014'): {'from': '2014-03', 'to': '2017-01-13', 'note': 'Suspended over the annexation of Crimea; Russia announced in January 2017 that it was leaving for good.', 'src': G8, 'quote': 'On 13 January 2017, Russia announced that it would permanently leave the G8 grouping', 'wiki': True}},
           'meta': {'gaps': 'The European Union takes part in every summit but is not a country and is not counted.'}},
    'g20': {'set': {(n, '1999'): {'note': None} for n in ('Argentina',)},
            'meta': {'gaps': 'The European Union and, since 2023, the African Union are members too, but not countries, so they are not counted or drawn. The United States kept South Africa out of the meetings it hosted in 2026; South Africa is still a member.'}},
    'eaeu': {'set': {('Armenia', '2015-01-02'): {'note': None}, ('Kyrgyzstan', '2015'): {'note': 'Joined in August 2015; sources differ on the day.'}, ('Moldova', '2017'): {'note': None}, ('Uzbekistan', '2020-12-11'): {'note': None}, ('Cuba', '2020-12-11'): {'note': None}, ('Iran', '2024-12-26'): {'note': None},
                     ('Myanmar', '2026-12-23'): {'note': 'Dated by the union’s own announcement.'}, ('Nicaragua', '2026-12-23'): {'note': 'Dated by the union’s own announcement.'}},
             'meta': {'gaps': 'Several exact days come from Wikipedia, because the union’s own pages give only the year.'}},
    # the council's dissolution ended the observers' status too; the article gives their first years
    'comecon': {'set': {**{(n, '1949-01'): {'note': None} for n in (*SU, 'Czechia', 'Slovakia')}, ('Albania', '1949-02'): {'note': 'Stopped taking part in 1961 and withdrew formally in 1987.'},
                        ('Vietnam', '1978-06'): {'note': None}, ('Vietnam', '1949'): {'note': 'Observer as North Vietnam.'}, ('China', '1949'): {'note': 'Stopped attending after 1961.'}},
                'add': [row(n, y, COM, f'{q} ({y})', END, 'observer', None if n != 'Yemen' else 'Observer as South Yemen.', **({'as': 'South Yemen'} if n == 'Yemen' else {})) for n, y, q in (('Mexico', '1975', 'Mexico'), ('Iraq', '1975', 'Iraq'), ('Angola', '1976', 'People’s Republic of Angola'), ('Nicaragua', '1984', 'Nicaragua'),
                        ('Mozambique', '1985', 'People’s Republic of Mozambique'), ('Afghanistan', '1986', 'Democratic Republic of Afghanistan'), ('Ethiopia', '1986', 'Ethiopia'), ('Laos', '1986', 'Laos'), ('Yemen', '1986', 'South Yemen'), ('Finland', '1973', 'Finland'))]
                       + [row(n, '1964', COM, 'Yugoslavia (1964)', END, 'partner', **{'as': 'Yugoslavia'}) for n in YU],
                'meta': {'endedNote': 'Its members’ governments had fallen or changed course in 1989–1990.', 'statusDefs': {'observer': {'text': 'Attended meetings or cooperated under an agreement, without membership.', 'src': COM}, 'partner': {'text': 'Associate: Yugoslavia took part in chosen areas from 1964.', 'src': COM}},
                         'gaps': 'All rows come from Wikipedia; no official list survives on a site we could open. North Korea was an observer too, but its dates are unclear. Observers are shown until the council was dissolved.'}},
    # a merged table cell hid their date from the helper; the member-states article gives it for each
    'caricom': {'add': [row('Dominica', '1974-05-01', CARI, 'Dominica 1 May 1974'), row('Grenada', '1974-05-01', CARI, 'Grenada 1 May 1974')],
                'set': {('Bahamas', '1983-07-04'): {'note': 'Member of the Community but not of its customs union.'}, ('Haiti', '2002-07-02'): {'note': 'Provisional member from 4 July 1998.'},
                        ('Haiti', '2004-02-29'): {'note': 'Suspended after the 2004 coup and the removal of the president.'}, ('Haiti', '2006-06'): {'note': 'Took its seat again in June 2006.'},
                        ('Montserrat', '1974-05-01'): {'note': 'British overseas territory, a full member in its own right.'}},
                'meta': {'officialCount': 15, 'gaps': 'The organisation’s own site could not be opened, so the dates come from Wikipedia. Observers are left out because no source gives their dates.'}},
    'asean': {'set': {('Timor-Leste', '2025-10-26'): {'note': None}, ('Papua New Guinea', '1976'): {'note': 'Observer that seeks membership.'}},
              'meta': {'gaps': 'The organisation’s own site refuses automated reading, so the dates come from Wikipedia.'}},
    # South Africa: the official pages give no date, Wikipedia does
    'sadc': {'add': [row('South Africa', '1994-08-30', W + 'Southern_African_Development_Community', 'Since 30 August 1994')]},
    # the present bank and treaties of the central CFA zone date from 1972, not from the CEMAC treaty of 1994
    'cfac': {'drop': '*', 'add': [row(n, '1972-11-22', BEAC, BEACQ, note='The central bank’s founding conventions were signed on this date; the franc itself goes back to 1945, under French rule.')
                                  for n in ('Cameroon', 'Central African Republic', 'Chad', 'Congo', 'Gabon')] + [row('Equatorial Guinea', '1985-01-01', BEAC, 'Equatorial Guinea joined the currency arrangement and BEAC on 1 January 1985')],
             'meta': {'founded': '1972-11-22', 'hq': 'Yaoundé', 'predecessor': 'Central Bank of the States of Equatorial Africa and Cameroon', 'predecessorSrc': BEAC, 'officialCount': 6,
                      'purpose': 'Six countries share the Central African CFA franc, issued by one central bank, the BEAC, and tied to the euro at a fixed rate with a guarantee from the French Treasury.', 'purposeSrc': BEAC,
                      'gaps': 'The dates come from Wikipedia: the bank’s own site did not open.', 'sources': [BEAC]}},
    # legal date = deposit of the ratification; the helper's 2009 for Burundi and Rwanda contradicts the article's own table
    'eac': {'set': {('Burundi', '2009-07-06'): {'from': '2007', 'quote': 'Burundi Gitega 2007', 'src': EAC, 'note': None}, ('Rwanda', '2009-07-06'): {'from': '2007', 'quote': 'Rwanda Kigali 2007', 'src': EAC, 'note': None},
                    ('DR Congo', '2022-03-29'): {'from': '2022-07-11', 'quote': 'officially became a member of the East African Community on 11 July 2022', 'src': EAC, 'note': None},
                    ('South Sudan', '2016-04'): {'note': 'Signed its treaty of accession in April 2016.'}, ('Somalia', '2024-03-04'): {'note': None}}},
    # Angola's exit day from the US energy agency; OPEC members took part in OPEC+ while they were in OPEC
    'opec': {'set': {('Angola', '2007'): {'to': '2024-01-01', 'note': 'Left over its production quota.', 'quote': 'would leave the Organization of the Petroleum Exporting Countries (OPEC) effective January 1, 2024', 'src': EIA, 'wiki': False},
                     ('Indonesia', '1962'): {'note': 'Let its membership lapse at the end of 2008.'}, ('Indonesia', '2016-01'): {'note': 'Froze its membership again at the end of the year.'},
                     ('Gabon', '1975'): {'note': None}, ('Gabon', '1995-01'): {'note': 'Froze its membership from January 1995.'}, ('United Arab Emirates', '1967'): {'note': 'Joined as the Emirate of Abu Dhabi.'}},
             'meta': {'statusDefs': {'suspended': {'text': 'Membership frozen: no part in the group’s decisions.', 'src': OPEC}}}},
    'opecplus': {'set': {('Congo', '2016'): {'from': '2018', 'note': 'Takes part as an OPEC member since 2018.', 'quote': 'Republic of the Congo Central Africa Since 2018', 'src': OPEC}},
                 'add': [row('Qatar', '2016', OPEC, 'Qatar left OPEC on 1 January 2019', '2019-01-01', note='Took part as an OPEC member until it left OPEC.'),
                         row('Ecuador', '2016', OPEC, 'rejoined in October 2007 before leaving again in January 2020', '2020-01-01', note='Took part as an OPEC member until it left OPEC.'),
                         row('Angola', '2016', EIA, 'would leave the Organization of the Petroleum Exporting Countries (OPEC) effective January 1, 2024', '2024-01-01', note='Took part as an OPEC member until it left OPEC.')],
                 'meta': {'gaps': 'Brazil is on some lists since 2025 with a special status that brings no production limits; no source we could read explains it, so it is left out.'}},
    'gecf': {'meta': {'gaps': 'The forum’s site gives no joining dates: apart from the 2001 founders, the year is the one in which a country signed the statute (Wikipedia). Former founders (Brunei, Indonesia, Malaysia, Oman, Turkmenistan) and observers without a date (Mozambique, Mauritania, Senegal, Malaysia, Norway) are left out.'}},
    # TFEU Art. 355 names the French overseas departments; ECB: the euro area includes them
    'eu': {'set': {('United Kingdom', '1973-01-01'): {'note': 'Left after the 2016 referendum.', 'src': 'https://european-union.europa.eu/principles-countries-history/history-eu/2020-today_en', 'quote': '31 January 2020 – United Kingdom leaves the EU'}},
           'add': [row(n, '1958', TFEU, T355, note='An overseas department of France and part of the EU’s territory; shown from France’s entry.', **{'as': 'France'}) for n in OVER],
           'meta': {'hq': 'Brussels', 'gaps': 'Greenland was inside from 1973 to 1985 as part of Denmark, and East Germany joined through unification in 1990; neither is drawn.'}},
    'euro': {'add': [row(n, '1999', ECB, 'including the overseas departments, territories and islands which are either part of, or associated with, euro area countries', note='Uses the euro as part of France.', **{'as': 'France'}) for n in (*OVER, 'Mayotte')],
             'meta': {'hq': 'Frankfurt', 'gaps': 'Andorra, Monaco, San Marino and the Vatican use the euro under agreements with the EU, and Kosovo and Montenegro without one; they are not members and are not drawn.'}},
    'efta': {'meta': {'hq': 'Geneva'}},
    'usmca': {'set': {(n, '1994-01-01'): {'note': NAFTA + x} for n, x in (('United States', ' At the joint review of 1 July 2026 it did not agree to renew the agreement in its present form; the agreement stays in force.'), ('Mexico', ''), ('Canada', ''))},
              'add': [row('Puerto Rico', '1994-01-01', CUSMA, 'which includes the 50 states, the District of Columbia, and Puerto Rico', note='Inside the agreement as part of the customs territory of the United States.', **{'as': 'United States'})]},
    # the enlargement article gives the Paraguayan suspension and Venezuela's entry
    'mercosur': {'set': {('Paraguay', '1991-03-26'): {'to': '2012-06-28', 'note': 'Founding member.'}, ('Argentina', '1991-03-26'): {'note': 'Founding member.'}, ('Brazil', '1991-03-26'): {'note': 'Founding member.'}, ('Uruguay', '1991-03-26'): {'note': 'Founding member.'},
                         ('Venezuela', '2016-12-01'): {'note': 'Suspended; Venezuela disputes it.'}, ('Bolivia', '2024-07-08'): {'note': None}},
                 'add': [row('Paraguay', '2012-06-28', ENL, 'until June 28, 2012, when Paraguay was suspended for breaching', '2013-08-15', 'suspended', 'Suspended after its parliament removed President Fernando Lugo.'),
                         row('Paraguay', '2013-08-15', ENL, 'On August 15, 2013, Mercosur lifted the suspension of Paraguay'),
                         row('Venezuela', '2012-07-31', ENL, 'this would be formally executed in Rio de Janeiro on July 31, 2012', '2016-12-01'),
                         row('Bolivia', '1996-12-17', ENL, 'Bolivia formalized its accession as an associate state at the 11th Mercosur Summit Meeting, in Fortaleza ( Brazil ), on December 17, 1996', '2024-07-08', 'partner'),
                         row('Peru', '2003', ENL, 'Peru formalized its association with Mercosur in 2003', None, 'partner')],
                 'meta': {'statusDefs': {'partner': {'text': 'Associate state: a free trade agreement with the bloc and a seat at some meetings, without a vote.', 'src': MERC}, 'suspended': {'text': 'Still a member on paper but shut out of the bloc’s decisions.', 'src': MERC}},
                          'gaps': 'The bloc’s own site refuses automated reading. The associates Chile, Colombia, Ecuador, Guyana, Panama and Suriname are not drawn, because no source we could read gives their dates.'}},
    'pacall': {'set': {**{(n, '2015-07-20'): {'note': 'Announced in 2011; the agreement took effect on 20 July 2015.'} for n in ('Chile', 'Colombia', 'Mexico', 'Peru')}, ('Singapore', '2022-01-26'): {'note': 'Shown from the signing of its free trade agreement with the alliance.'}}},
    'can': {'set': {('Chile', '1969'): {'note': 'Founding member; withdrew in 1976.'}, ('Chile', '2006'): {'note': None}, ('Venezuela', '1973'): {'note': 'Announced its withdrawal in April 2006.'}}},
    # the AU's own list decides (DECISIONS.md): it lists the Sahrawi Republic as a party and Somalia as a signatory
    'afcfta': {'add': [row('Western Sahara', '2019-04-30', AU, '41 Sahrawi Arab Democratic Republic 21/03/2018 27/04/2019 30/04/2019', note='Party as the Sahrawi Arab Democratic Republic, which claims the whole territory; Morocco also claims it and controls most of it.'),
                       row('Somalia', '2018-03-21', AU, '45 Somalia 21/03/2018 - -', status='partner', note='Signed, not ratified: no instrument of ratification deposited.')]},
    'ecowas': {'set': {('Burkina Faso', '1975-05-28'): {'to': '2022-01-28', 'note': None}, ('Guinea', '1975-05-28'): {'to': '2021-09-08', 'note': None}, ('Guinea-Bissau', '1975-05-28'): {'note': None}, ('Mali', '1975-05-28'): {'note': None},
                       ('Guinea-Bissau', '2025-11-27'): {'note': 'Suspended after the coup of November 2025.'}, ('Mali', '2021-05-30'): {'note': 'Suspended after its second coup in nine months; left on 29 January 2025.'}, ('Niger', '1975-05-28'): {'note': 'Sanctioned after the coup of July 2023; left on 29 January 2025.'},
                       ('Cabo Verde', '1977'): {'note': None}, ('Mauritania', '1975-05-28'): {'note': None}, ('Mauritania', '2017-08'): {'note': 'Associate: signed an agreement in August 2017.'}},
               'add': [row('Burkina Faso', '2022-01-28', ECO, 'On 28 January 2022, Burkina Faso was suspended from ECOWAS following a military coup', '2025-01-29', 'suspended', 'Suspended after the coup of January 2022; left on 29 January 2025.'),
                       row('Guinea', '2021-09-08', ECO, 'Guinea was also suspended on 8 September 2021', '2026-01-28', 'suspended', 'Suspended after the coup of September 2021.'),
                       row('Guinea', '2026-01-28', ECO, 'On 28 January 2026, Guinea had its suspension lifted')],
               'meta': {'gaps': 'Earlier suspensions (Guinea-Bissau 2012, Mali 2012 and 2020, Côte d’Ivoire 2010 and others) are not shown: no source we could read gives their start and end.'}},
    'cfaw': {'set': {**{(n, '1962-05-12'): {'note': 'The treaty was signed on this date and took effect on 1 November 1962.'} for n in ('Benin', 'Burkina Faso', "Côte d'Ivoire", 'Niger', 'Senegal')}, ('Mali', '1962-05-12'): {'note': 'Signed the treaty, then left on 1 July 1962 for a currency of its own.'},
                     ('Mali', '1984-02-17'): {'note': 'Came back: date of its accession agreement.'}, ('Mauritania', '1962-05-12'): {'note': 'Left to set up its own currency, the ouguiya.'}, ('Togo', '1963-12-17'): {'note': None}, ('Guinea-Bissau', '1997-05-02'): {'note': None}},
             'meta': {'hq': 'Dakar', 'purpose': 'Eight countries share the West African CFA franc, issued by one central bank, the BCEAO.', 'predecessor': None}},
    'aiib': {'set': {('Afghanistan', '2017-10-13'): {'note': None}, ('Myanmar', '2015-12-25'): {'note': None}}, 'meta': {'gaps': 'The bank speaks of 111 approved members; five of them have not completed their membership and are not shown (Bolivia, Colombia, Lebanon, Nigeria, Venezuela).', 'hq': 'Beijing', 'purpose': 'Lends for infrastructure in Asia and beyond. Votes follow the capital each member holds.'}},
    'ndb': {'meta': {'gaps': 'Six approved countries have not completed their membership and are not shown (Angola, Belarus, Ethiopia, Indonesia, Uruguay, Zimbabwe). The bank publishes its capital shares without a date.', 'hq': 'Shanghai', 'purpose': 'The bank founded by the BRICS countries. It lends for infrastructure and sustainable development; votes follow the capital each member holds.'}},
    'rcep': {'meta': {'gaps': 'Myanmar ratified in 2021, but the agreement has not taken effect for it, so it is not shown. The dates come from Wikipedia.'}},
    'cptpp': {'meta': {'gaps': 'Costa Rica signed its accession in May 2026; the agreement has not taken effect for it, so it is not shown. The dates come from Wikipedia.'}},
    'oecd': {'meta': {'gaps': 'The organisation’s own site refuses automated reading, so the dates come from Wikipedia (day of deposit of the ratification). Territories covered through the Netherlands and the United Kingdom are not drawn.'}},
    'gcc': {'set': {('Qatar', '1981-05-25'): {'note': 'Blockaded by Bahrain, Saudi Arabia and the United Arab Emirates (and Egypt) from June 2017 to January 2021; it stayed a member.'}}},
}

# groups whose helper notes talk to the editor: every note not written above is dropped
MUTE = {'gecf', 'opecplus', 'opec', 'gcc', 'sadc', 'eac', 'afcfta', 'efta'}
KEEP = {'sadc': {('Madagascar', '2009'): 'Suspended after the 2009 coup.', ('Seychelles', '1997-09'): 'Withdrew in 2004 and came back in 2008.', ('Comoros', '2018-08'): 'Admitted in August 2017, full member a year later.'},
        'afcfta': {(n, None): 'Signed, not ratified: no instrument of ratification deposited.' for n in ('Libya', 'South Sudan', 'Sudan', 'Benin')},
        'efta': {('Austria', '1960'): 'Left to join the EU.', ('Sweden', '1960'): 'Left to join the EU.', ('Finland', '1986'): 'Left to join the EU.', ('Denmark', '1960'): 'Left to join the European Economic Community.', ('United Kingdom', '1960'): 'Left to join the European Economic Community.',
                 ('Portugal', '1960'): 'Left to join the European Economic Community.', ('Finland', '1961'): 'Associate member.'},
        'opecplus': {('United Arab Emirates', '2016'): 'Left OPEC and OPEC+ on 1 May 2026.'}}
GAPS = {'sadc': 'Founding members are shown from the signing of the 1992 treaty. Several joining dates are known by year only.', 'eac': 'The dates come from Wikipedia, because the community’s own site refuses automated reading.',
        'gcc': 'The dates come from Wikipedia, because the council’s own site refuses automated reading.', 'opec': 'The dates come from Wikipedia, because OPEC’s own site refuses automated reading; most joining dates are known by year only.',
        'afcfta': 'Members are shown from the day they deposited their ratification, as in the African Union’s status list of 22 May 2026.', 'efta': 'EFTA’s own timeline gives years only.',
        'can': 'The community’s own chronology gives years only.', 'pacall': 'Observer states (more than 60) are not drawn. The dates come from Wikipedia.', 'usmca': 'The timeline starts with NAFTA, the agreement the USMCA replaced.', 'cfaw': 'Mali, Burkina Faso and Niger left ECOWAS in 2025 but still use the franc and are on the central bank’s member list.', 'opecplus': 'Countries outside OPEC are shown from 2016, when the agreement was made. Brazil has a special status since 2025 that brings no production limits; it is left out for lack of a readable source.'}
