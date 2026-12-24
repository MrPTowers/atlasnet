"""Jobs for the second source pass: every entry that rests on Wikipedia, 8 per job, active ones first (US first), with the
references its article cites as leads. Usage: python3 pipelines/bases/src2/make_jobs.py"""
import json, os, re, sys, urllib.parse as U
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
import look
MIL = re.compile(r'\.mil(\.\w\w)?(/|$)|//[^/]*(army|navy|airforce|raf\.mod|defen[cs]e|mindef|mil\.|forces)[^/]*/', re.I)
KEY = re.compile(r'protest|troops|soldier|base|crash|pollut|contamin|rape|evict|deploy|withdraw|clos|hand(ed)? over|strike|drone|agreement|lease|army|forces|court|torture', re.I)
D = json.load(open(look.ART, encoding='utf-8'))


def refs(src):
    m = re.match(r'https?://(\w+)\.(?:m\.)?wikipedia\.org/wiki/([^#?]+)', src); p = look.local(m[1], U.unquote(m[2]), D)
    if not p: return []
    out, seen = [], set()
    for r in re.findall(r'<ref[^>/]*>(.*?)</ref>', p['revisions'][0]['slots']['main']['content'], re.S):
        u = re.search(r'https?://[^\s|\]}<"]+', r); t = re.search(r'\|\s*title\s*=\s*([^|}]+)', r) or re.search(r'\[https?://\S+ ([^\]]+)\]', r)
        if not u or u[0] in seen or 'wikipedia.org' in u[0]: continue
        seen.add(u[0]); t = t[1].strip()[:120] if t else ''; a = re.search(r'\|\s*archive-?url\s*=\s*(\S+?)\s*(?:\||\}|$)', r)
        out.append((MIL.search(u[0]) is not None, not KEY.search(t), {'title': t, 'url': u[0], **({'archive': a[1]} if a and a[1] != u[0] else {})}))
    return [('MILITARY ' if m else '') + ' | '.join(x.values()) for m, _, x in sorted(out, key=lambda x: x[:2])][:22]


def main():
    B = [b for b in json.load(open(f'{H}/../../../site/data/bases.json', encoding='utf-8'))['bases'] if b['wiki']]
    B.sort(key=lambda b: (b['status'] == 'closed', b['owner'] != 'United States', b['owner'], b['host'], b['name']))
    for i in range(0, len(B), 8):
        L = [{**{k: b[k] for k in ('id', 'name', 'owner', 'host', 'place', 'type', 'status', 'since', 'until', 'ended', 'use', 'troops', 'src')},
              'has': {k: [r['text'] for r in b[k]] for k in ('resistance', 'harm', 'wars')}, 'leads': refs(b['src'])} for b in B[i:i + 8]]
        json.dump(L, open(f'{H}/jobs/S{i // 8 + 1:02d}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'S{i // 8 + 1:02d}', len(L), sum(len(x['leads']) for x in L), ', '.join(x['id'] for x in L))


if __name__ == '__main__': main()
