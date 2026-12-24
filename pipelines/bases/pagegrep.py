"""Sentences of a web page that match. Usage: pagegrep.py '<regex>' <url> ..."""
import re, subprocess, sys, os
L = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look.py')
P = [(u, subprocess.Popen([sys.executable, L, 'page', u], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for u in sys.argv[2:]]
for u, p in P:
    try: t = p.communicate(timeout=50)[0]
    except subprocess.TimeoutExpired: p.kill(); print('##', u, 'timeout'); continue
    print('##', u, '|', t.split('\n')[0][:120]); n = 0; seen = set()
    for s in re.split(r'(?<=[.!?”"])\s+(?=[A-Z“"])', t.replace('\n', ' ')):
        if re.search(sys.argv[1], s, re.I) and 30 < len(s) and s not in seen and n < 3200: seen.add(s); s = s[-450:] if len(s) > 450 else s; n += len(s); print('  -', s.strip())
