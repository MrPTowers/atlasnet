"""Trade totals per reporter from UN Comtrade into $ECON_HOME/raw/ct (throttled: about 2 s a call).

Set ECON_PREV to the published economy.json to ask only for years newer than the ones it has (monthly refresh);
COMTRADE_MIN = minutes after which it stops (the rest keep their published figures through ECON_PREV in econ_build.py).
"""
import datetime
import os as _os
E = _os.environ.get('ECON_HOME', _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), 'raw', 'econ'))
import json,subprocess,time,os
os.makedirs(E + '/raw/ct',exist_ok=True)
R=json.load(open(E + '/raw/ct_reporters.json'))['results']
R=[r for r in R if not r.get('isGroup') and (r.get('entryExpiredDate') is None)]
Y=datetime.date.today().year-1; YRS=(Y,Y-1,Y-2,Y-3)
PREV=os.environ.get('ECON_PREV'); HAVE={}
if PREV: HAVE={c['iso3']:c['partners']['year'] for c in json.load(open(PREV))['countries'].values() if c.get('partners')}
END=time.time()+60*float(os.environ.get('COMTRADE_MIN','1000'))
# which years each reporter has published (one call a year); without it every reporter is asked year by year
AV={}
for yr in YRS:
    for t in range(4):
        out=subprocess.run(['curl','-s','--max-time','60',f'https://comtradeapi.un.org/public/v1/getDa/C/A/HS?period={yr}'],capture_output=True,text=True).stdout
        try: d=json.loads(out)
        except Exception: d={}
        if d.get('data'):
            for x in d['data']: AV.setdefault(x['reporterCode'],[]).append(yr)
            break
        time.sleep(10*(t+1))
    else: AV={}; break  # no list: ask everyone
    time.sleep(1.2)
have=lambda r: HAVE.get('TWN' if r['reporterCode']==490 else r.get('reporterCodeIsoAlpha3'),0)
years=lambda r: [y for y in (AV.get(r['reporterCode'],[]) if AV else YRS) if y>have(r)]
R=sorted((r for r in R if years(r)),key=lambda r:(have(r),r['reporterCode']))  # the oldest figures first: what isn't reached today comes next month
print(len(R),'reporters with a newer year',flush=True)
for r in R:
    code=r['reporterCode'];f=f'{E}/raw/ct/{code}.json'
    if os.path.exists(f) and os.path.getsize(f)>200: continue
    if time.time()>END: print('time is up, the rest keep their published figures',flush=True); break
    for yr in years(r):
        u=f"https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode={code}&period={yr}&cmdCode=TOTAL&flowCode=X,M&partner2Code=0&customsCode=C00&motCode=0"
        d=None
        for t in range(5):  # a throttled or failed call is retried for the same year; only a real empty answer moves to an older year
            out=subprocess.run(['curl','-s','--max-time','60',u],capture_output=True,text=True).stdout
            try: d=json.loads(out)
            except Exception: d=None
            if isinstance(d,dict) and 'data' in d and not d.get('error'): break
            d=None; time.sleep(10*(t+1))
        if d is None: print('FAIL',code,yr,flush=True); break  # keep trying this reporter next run, never fall back on an error
        if d.get('data'): json.dump({'year':yr,'data':d['data']},open(f,'w'));break
        time.sleep(1.2)
    time.sleep(1.2)
print('done',len(os.listdir(E + '/raw/ct')))
