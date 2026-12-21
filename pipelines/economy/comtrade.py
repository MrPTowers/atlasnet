import os as _os
E = _os.environ.get('ECON_HOME', _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), 'raw', 'econ'))
import json,subprocess,time,os
os.makedirs(E + '/raw/ct',exist_ok=True)
R=json.load(open(E + '/raw/ct_reporters.json'))['results']
R=[r for r in R if not r.get('isGroup') and (r.get('entryExpiredDate') is None)]
for r in R:
    code=r['reporterCode'];f=f'{E}/raw/ct/{code}.json'
    if os.path.exists(f) and os.path.getsize(f)>200: continue
    for yr in (2024,2023,2022):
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
