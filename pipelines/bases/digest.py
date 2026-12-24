"""Print what an article says about foreign forces. Usage: digest.py '<regex>' '<title>[|lang]' ..."""
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look


def clean(t):
    t = re.sub(r'<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->', '', t, flags=re.S)
    for _ in range(4): t = re.sub(r'\{\{(convert|cvt)\|([\d.,]+)\|(\w+)[^{}]*\}\}', r'\2 \3', t); t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]|]*)\]\]', r'\1', t)
    return re.sub(r"'{2,}|<[^>]+>", '', t)


rx = re.compile(sys.argv[1], re.I)
for a in sys.argv[2:]:
    t, _, lang = a.partition('|'); lang = lang or 'en'
    p = look.local(lang, t) or look.raw(lang, t)
    if p.get('missing'): print('##', a, 'MISSING'); continue
    c = p['revisions'][0]['slots']['main']['content']; x = (p.get('coordinates') or look.dms(c) or [None])[0]
    print('##', p['title'], (round(x['lat'], 4), round(x['lon'], 4)) if x else 'no coordinates')
    S = [s.strip() for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])|\n', clean(c)) if rx.search(s) and len(s) > 40]
    n = 0
    for s in S:
        if n > 2600: break
        s = s[:420]; n += len(s); print('  -', s)
