"""The political groups in the wikitext of a chamber's Wikipedia infobox, as comparable lines (used by watch.py)."""
import re

CLEAN = re.compile(r'(?s)<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>|<noinclude>.*?</noinclude>')
FIELD = re.compile(r'\n\s*\|\s*(?:political_groups|party_groups|groups)\d*\s*=')
SUB = re.compile(r'\{\{\s*([^|{}#\n]*(?:political groups|parliamentary groups|composition|party list|party standings)[^|{}\n]*)', re.I)
BLOC = re.compile(r'government|opposition|coalition|support|majority|cabinet', re.I)


def templates(body):
    return sorted({m.strip()[:1].upper() + m.strip()[1:] for m in SUB.findall(body)})


def field(text):
    out = []
    for m in FIELD.finditer(text):
        depth, i = 0, m.end()
        while i < len(text):
            two = text[i:i + 2]
            if two in ('{{', '[['):
                depth += 1; i += 2; continue
            if two in ('}}', ']]'):
                if depth == 0:
                    break
                depth -= 1; i += 2; continue
            if depth == 0 and re.match(r'\n\s*\|\s*\w+\s*=', text[i:i + 60]):
                break
            i += 1
        out.append(text[m.end():i])
    return '\n'.join(out)


def groups(text, sub):
    """Lines with a seat count and bloc headings. `sub` = {'Template:X': wikitext} of the templates the field uses."""
    body = field(CLEAN.sub('', text))
    body = '\n'.join([body, *(CLEAN.sub('', sub.get('Template:' + t, '')) for t in templates(body))])
    L = []
    for x in re.split(r'\n|<br ?/?>', body):
        x = re.sub(r'style=[^|]*|#[0-9A-Fa-f]{6}|</?\w+[^>]*>', ' ', x)
        x = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', x).replace("'''", '').replace('&nbsp;', ' ')
        x = ' '.join(re.sub(r'[{}|*:]', ' ', x).split())
        if re.search(r'\(\s*\d|\s\d{1,4}$', x) or BLOC.search(x):
            L.append(x[:120])
    return L
