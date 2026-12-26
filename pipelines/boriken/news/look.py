"""Headlines from the outlets' open feeds, and one article as plain text.

    python3 -m pipelines.boriken.news.look feeds 2026-12-22 2026-12-25     (all headlines of those days)
    python3 -m pipelines.boriken.news.look feeds 2026-12-22 2026-12-25 'uni[oó]n|huelga'
    python3 -m pipelines.boriken.news.look war 2026-12-22 2026-12-25       (headlines on war and intervention in the Caribbean: the `watch` check of NEWS.md)
    python3 -m pipelines.boriken.news.look read <url> ...                  (a page; for claridadpuertorico.com and periodismoinvestigativo.com,
                                                                            whose pages are closed to scripts, the text in their own open feed)"""
import html
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

FEEDS = {'NotiCel': 'https://noticel.com/feed/', 'Metro': 'https://www.metro.pr/arc/outboundfeeds/rss/', 'Radio Isla': 'https://radioisla.tv/feed/',
         'Es Noticia': 'https://esnoticiapr.com/feed/', 'Ey Boricua': 'https://eyboricua.com/feed/', 'Claridad': 'https://claridadpuertorico.com/feed/',
         'Centro de Periodismo Investigativo': 'https://periodismoinvestigativo.com/feed/', 'Bandera Roja': 'https://www.bandera.org/feed/'}
MAPS = {'El Nuevo Día': 'https://www.elnuevodia.com', 'Primera Hora': 'https://www.primerahora.com'}      # no feed, but an open news sitemap (named in robots.txt)
BYFEED = ('claridadpuertorico.com', 'periodismoinvestigativo.com')
AST = timezone(timedelta(hours=-4))


def get(u):
    return subprocess.run(['curl', '-sL', '--compressed', '--max-time', '40', u], capture_output=True).stdout.decode('utf8', 'ignore')


def text(s):
    s = re.sub(r'<(script|style|nav|header|footer|noscript|svg)\b[^>]*>.*?</\1>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'</(p|h\d|li|div|br)>|<br\s*/?>', '\n', s, flags=re.I)
    return re.sub(r'\s*\n\s*', '\n', re.sub(r'[ \t\xa0]+', ' ', html.unescape(re.sub(r'<[^>]*>', '', s)))).strip()


def items(name):
    if name in MAPS:
        for n in ('', '&from=100'):
            for i in re.findall(r'<url>(.*?)</url>', get(f'{MAPS[name]}/arc/outboundfeeds/news-sitemap/?outputType=xml{n}'), re.S):
                g = lambda t: html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', (re.search(rf'<{t}>(.*?)</{t}>', i, re.S) or ['', ''])[1])).strip()
                try:
                    day = datetime.fromisoformat(g('news:publication_date').replace('Z', '+00:00')).astimezone(AST).date().isoformat()
                except ValueError:
                    continue
                yield {'day': day, 'title': g('news:title') + (f' [{g("news:keywords")}]' if g('news:keywords') else ''), 'url': g('loc'), 'body': ''}
        return
    for i in re.findall(r'<item>(.*?)</item>', get(FEEDS[name]), re.S):
        g = lambda t: re.sub(r'<!\[CDATA\[|\]\]>', '', (re.search(rf'<{t}[^>]*>(.*?)</{t}>', i, re.S) or ['', ''])[1]).strip()
        try:
            day = parsedate_to_datetime(g('pubDate')).astimezone(AST).date().isoformat()
        except (TypeError, ValueError):
            continue
        yield {'day': day, 'title': html.unescape(g('title')), 'url': html.unescape(g('link')).split('?utm')[0], 'body': g('content:encoded') or g('description')}


def article(u):
    """the text of an article: its page, or the outlet's own feed where the page is closed to scripts"""
    if any(d in u for d in BYFEED):
        for n in ('Claridad', 'Centro de Periodismo Investigativo'):
            for i in items(n):
                if i['url'].rstrip('/') == u.split('?')[0].rstrip('/'):
                    return i['title'] + '\n' + text(i['body'])
        return ''
    return text(get(u))


WAR = r'cuba|guant[aá]namo|venezuela|\bhait|southcom|comando sur|mando sur|roosevelt roads|vieques|muñiz|buque de guerra|portaaviones|tropas|marines|infanter[ií]a de marina|militar|warship|troops|intervenci[oó]n|invasi[oó]n'

if __name__ == '__main__':
    if sys.argv[1] == 'war':
        sys.argv = [sys.argv[0], 'feeds', *sys.argv[2:4], WAR]
    if sys.argv[1] == 'read':
        for u in sys.argv[2:]:
            t = article(u)
            m = max((x for x in re.finditer(r'[^\n]{200,}', t)), key=lambda x: 0, default=None)
            print('#####', u, '\n' + t[max(0, (m.start() if m else 0) - 500):][:6000])
    else:
        a, z, rx = sys.argv[2], sys.argv[3], re.compile(sys.argv[4] if len(sys.argv) > 4 else '.', re.I)
        with ThreadPoolExecutor(8) as ex:
            for n, l in zip([*MAPS, *FEEDS], ex.map(lambda n: list(items(n)), [*MAPS, *FEEDS])):
                l = [i for i in l if a <= i['day'] <= z and rx.search(i['title'])]
                print(f'== {n}: {len(l)}')
                for i in l:
                    print(i['day'][5:], i['title'], '|', i['url'])
