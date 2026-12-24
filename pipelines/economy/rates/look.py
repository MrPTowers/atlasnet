"""Read a page or PDF as text, for the policy-rate research (needs curl and pdftotext).
  python3 look.py <url> ['<regex>']     prints the text, or only the passages around each match"""
import html, os, re, subprocess, sys, tempfile


def text(url, limit=45):
    """-> page text with single spaces; '' when the site refuses, fails or has no readable text."""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'f')
        r = subprocess.run(['curl', '-sSL', '--compressed', '--max-time', str(limit), '-o', f, '-w', '%{http_code}', url], capture_output=True, text=True)
        if r.stdout.strip() != '200' or not os.path.exists(f):
            print(f'HTTP {r.stdout.strip()} {r.stderr.strip()[:120]}', file=sys.stderr)
            return ''
        b = open(f, 'rb').read()
        if b[:5] == b'%PDF-':
            t = subprocess.run(['pdftotext', '-layout', f, '-'], capture_output=True).stdout.decode('utf-8', 'replace')
        else:
            t = re.sub(r'(?is)<(script|style|noscript)\b.*?</\1>', ' ', b.decode('utf-8', 'replace'))
            t = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', t))
    return re.sub(r'\s+', ' ', t).strip()


if __name__ == '__main__':
    t = text(sys.argv[1])
    print(len(t), 'characters')
    if len(sys.argv) < 3:
        print(t[:6000])
    else:
        end = 0
        for m in re.finditer(sys.argv[2], t, re.I):
            if m.start() >= end:
                end = m.end() + 220
                print('-', t[max(0, m.start() - 220):end])
