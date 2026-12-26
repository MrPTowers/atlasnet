"""Downloads a page or PDF as plain text, to look for a quoted passage in it (texts.py --check, news/check.py). Standard library only: the nightly run has no .venv."""
import html
import re
import subprocess


def page(u):
    raw = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '40', u], capture_output=True).stdout
    if raw[:4] == b'%PDF':
        raw = subprocess.run(['pdftotext', '-layout', '-', '-'], input=raw, capture_output=True).stdout
    s = raw.decode('utf8', 'ignore') if b'ISO-8859-1' not in raw[:80] else raw.decode('latin-1')
    s = re.sub(r'<(script|style|sup)[^>]*>.*?</\1>', '', s, flags=re.S)
    return html.unescape(re.sub('<[^>]*>', ' ', s))
