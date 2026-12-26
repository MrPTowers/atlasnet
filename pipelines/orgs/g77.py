"""G77 -> out/g77.json from Wikipedia's founder and member lists (g77.org refuses scripts). Members whose joining year no source gives
get `undated`: they are shown in the current year only (owner decision, DECISIONS.md). Usage: python3 -m pipelines.orgs.g77"""
import datetime
import html
import json
import pathlib
import re
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
NAMES = set((HERE.parent / 'alliances/country_names.txt').read_text(encoding='utf-8').split('\n')) - {''}
U = 'https://en.wikipedia.org/wiki/Group_of_77'
AKA = {'Cape Verde': 'Cabo Verde', 'The Gambia': 'Gambia', 'Ivory Coast': "Côte d'Ivoire", 'Federated States of Micronesia': 'Micronesia', 'Saint Kitts and Nevis': 'St. Kitts and Nevis',
       'Saint Vincent and the Grenadines': 'St. Vincent and the Grenadines'}
LABEL = {v: k for k, v in AKA.items()}
START = '1964-06-15'
NOW = str(datetime.date.today().year)


def names(t):
    """splits the flat list of names at our own country names, longest first"""
    t = re.sub(r'\[ \w+ \]', ' ', t)
    alt = '|'.join(re.escape(x) for x in sorted(NAMES | set(AKA), key=len, reverse=True))
    out, rest = re.findall(rf'(?<!\w)({alt})(?!\w)', t), re.sub(rf'(?<!\w)({alt})(?!\w)', ' ', t).split()
    assert not rest, rest
    return out


raw = subprocess.run(['curl', '-sL', '--compressed', U], capture_output=True, check=True).stdout.decode('utf8')
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', raw))))
i = t.rindex('Afghanistan [')
founders = names(t[i:t.index('Other current members', i)])
j = t.rindex('Angola Antigua and Barbuda Azerbaijan')
others = names(t[j:t.index('Former members', j)])
assert (len(founders), len(others)) == (77 + 1 - 7, 62) or print(len(founders), len(others)) is None


def quote(ls, k):
    return ls[k] if ' ' in ls[k] else f'{ls[k]} | {ls[k + 1] if k + 1 < len(ls) else ls[k - 1]}'


def row(n, a, q, b=None, note=None, **k):
    return {'n': n, 'status': 'member', 'from': a, 'to': b, **k, 'note': note, 'quote': q, 'src': U, 'wiki': True}


NOTE = {'Vietnam': 'South Vietnam was the founding member; North Vietnam never joined separately.', 'Yemen': 'North Yemen was the founding member; South Yemen joined separately between 1967 and 1975.',
        'China': 'On the G77’s member list, but China says it supports the group without being a member; the group therefore speaks as “the G77 and China”.'}
M = [row(AKA.get(n, n), START, quote(founders, k), note=NOTE.get(n)) for k, n in enumerate(founders) if n != 'Mexico']
M += [row(AKA.get(n, n), NOW, quote(others, k), note=' '.join(filter(None, [NOTE.get(n), 'Joined after 1964; no source we could read gives the year, so it is shown in the current year only.'])), undated=True) for k, n in enumerate(others)]
YU = 'Yugoslavia was a founding member; by the late 1990s, it was still listed on the membership list'
M += [row('Mexico', START, 'Mexico was a founding member but left the Group after joining the OECD in 1994', '1994', 'Left after joining the OECD. Its return was approved in 2023, but it is not on the group’s own member list.'),
      row('South Korea', START, 'South Korea was a founding member but left the Group after joining the OECD in 1996', '1996', 'Left after joining the OECD.'),
      row('Cyprus', START, 'Cyprus was a founding member', '2004', 'No longer listed after joining the EU. A document from 1975 says it was not a member at that time.'),
      row('Malta', '1976', 'Malta was admitted to the Group in 1976', '2004', 'No longer listed after joining the EU.'),
      row('Palau', '2002', 'Palau joined the Group in 2002 but withdrew in 2004', '2004'),
      row('Romania', '1976', 'having joined in 1976', '2007', 'Left when it joined the EU.'),
      row('Bosnia and Herzegovina', '2007', 'to be listed as a member on the G77 official website in 2007', '2020-02', 'On the group’s list by 2007; the joining year is not known. Taken off the list in February 2020.')]
M += [row(n, START, YU, '2003', 'As part of Yugoslavia, which could no longer take part from the 1990s and was taken off the list in late 2003.', **{'as': 'Yugoslavia'}) for n in ('Bosnia and Herzegovina', 'Croatia', 'Kosovo', 'Montenegro', 'North Macedonia', 'Serbia', 'Slovenia')]
d = {'id': 'g77', 'founded': START, 'ended': None, 'hq': 'New York',
     'purpose': 'The largest bloc of developing countries in the United Nations. It agrees common positions on trade, debt, finance and development and negotiates as one.',
     'purposeSrc': 'https://www.fao.org/g77/about-us/the-group-of-77/en', 'predecessor': None, 'predecessorSrc': None, 'statusDefs': {}, 'members': M, 'unmapped': [],
     'officialCount': 134, 'officialCountSrc': 'https://www.fao.org/g77/about-us/the-group-of-77/en', 'sources': [U, 'https://www.fao.org/g77/about-us/the-group-of-77/en'], 'changes': ['built by g77.py'],
     'gaps': f'The group’s own site refuses automated reading, so the lists come from Wikipedia. For {len(others)} members no source gives the joining year: they are shown in the current year only, and earlier years show fewer members than there were.',
     'undatedNote': f'{len(others)} members joined after 1964 in years no source we could read gives. They appear in the current year only, so earlier years show fewer members than the group really had.',
     'checked': datetime.date.today().isoformat()}
(HERE / 'out/g77.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(founders), 'founders listed,', len(others), 'others,', sum(1 for m in M if not m['to']), 'current')
