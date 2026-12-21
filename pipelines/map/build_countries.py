"""Country/territory shapes for fills and picking (site/data/countries.json).

Usage: python build_countries.py <ne_50m_admin_0_countries.geojson> <ne_50m_admin_0_breakaway_disputed_areas.geojson> <out countries.json>
Source: Natural Earth 1:50m (public domain). Names follow Natural Earth's short NAME; id = ISO 3166 numeric (None where NE has -99).
"""
import json, sys
from shapely.geometry import shape, mapping
from shapely.ops import unary_union
from shapely import set_precision
SRC,DIS,OUT=sys.argv[1:4]
src=json.load(open(SRC,encoding='utf-8'))
dis=json.load(open(DIS,encoding='utf-8'))
def P(f,k):
    p=f['properties'];return p.get(k,p.get(k.lower(),p.get(k.upper())))
def iso_n(f):
    for k in ('ISO_N3','ISO_N3_EH'):  # NE leaves ISO_N3 at -99 for France and Norway
        v=P(f,k);v=str(v) if v is not None else None
        if v not in (None,'-99','-099'): return v.zfill(3)
    return None
D={P(f,'BRK_NAME'):shape(f['geometry']).buffer(0) for f in dis['features']}
C={}
ids={}
pops={}
def unwrap(r):
    out=[list(r[0])]
    for x,y in r[1:]:
        px=out[-1][0]
        while x-px>180: x-=360
        while x-px<-180: x+=360
        out.append([x,y])
    return out
def fix(g):
    if g['type']=='Polygon': g['coordinates']=[unwrap(r) for r in g['coordinates']]
    else: g['coordinates']=[[unwrap(r) for r in p] for p in g['coordinates']]
    return g
for f in src['features']:
    n=P(f,'NAME')
    g=fix(f['geometry']) if n in ('Russia','Fiji') else f['geometry']
    C[n]=shape(g).buffer(0); ids[n]=f.get('id') or iso_n(f); pops[n]=P(f,'POP_EST') or 0
def move(piece, frm, to):
    p=D[piece]
    C[frm]=C[frm].difference(p.buffer(0.02)) if frm else None
    C[to]=unary_union([C[to],p]).buffer(0)
# Natural Earth splits Russia and Fiji at 180°: carry the pieces west of the line across (+360) so each stays one shape
# that runs past 180, as the page's antimeridian handling (two copies of the patch) expects
from shapely import affinity
for n in ('Russia','Fiji'):
    parts=list(C[n].geoms) if C[n].geom_type=='MultiPolygon' else [C[n]]
    C[n]=unary_union([affinity.translate(p,360,0) if p.centroid.x<0 else p for p in parts]).buffer(0)  # both lie east of Greenwich, so a western piece is across the line
move('Crimea','Russia','Ukraine')
move('Golan Heights','Israel','Syria')
for a,b in [('Somaliland','Somalia'),('N. Cyprus','Cyprus'),('Siachen Glacier','India')]:
    C[b]=unary_union([C[b],C.pop(a)]).buffer(0)
# friendly names
REN={'United States of America':'United States','Dem. Rep. Congo':'DR Congo','Central African Rep.':'Central African Republic','Bosnia and Herz.':'Bosnia and Herzegovina','Dominican Rep.':'Dominican Republic','Eq. Guinea':'Equatorial Guinea','S. Sudan':'South Sudan','Solomon Is.':'Solomon Islands','Marshall Is.':'Marshall Islands','N. Mariana Is.':'Northern Mariana Islands','Cayman Is.':'Cayman Islands','Falkland Is.':'Falkland Islands','Faeroe Is.':'Faroe Islands','Cook Is.':'Cook Islands','U.S. Virgin Is.':'U.S. Virgin Islands','British Virgin Is.':'British Virgin Islands','Turks and Caicos Is.':'Turks and Caicos Islands','W. Sahara':'Western Sahara','Fr. Polynesia':'French Polynesia','Fr. S. Antarctic Lands':'French Southern Lands','Heard I. and McDonald Is.':'Heard and McDonald Islands','S. Geo. and the Is.':'South Georgia','St. Vin. and Gren.':'St. Vincent and the Grenadines','Antigua and Barb.':'Antigua and Barbuda','St. Kitts and Nevis':'St. Kitts and Nevis','São Tomé and Principe':'São Tomé and Príncipe','Wallis and Futuna Is.':'Wallis and Futuna','St. Pierre and Miquelon':'St. Pierre and Miquelon','Br. Indian Ocean Ter.':'British Indian Ocean Territory','Indian Ocean Ter.':'Australian Indian Ocean Territories','Ashmore and Cartier Is.':'Ashmore and Cartier Islands','eSwatini':'Eswatini','Macedonia':'North Macedonia','Czechia':'Czechia','Côte d\'Ivoire':'Côte d\'Ivoire'}
feats=[]
for n,g in C.items():
    s0=set_precision(g.simplify(0.03, preserve_topology=True),0.01)
    if s0.is_empty and pops.get(n,0)>0: s0=set_precision(g,0.01)  # inhabited micro-states (Vatican) vanish when simplified; uninhabited specks stay out
    if s0.is_empty and pops.get(n,0)>0: s0=set_precision(g.envelope.buffer(0.006,join_style=2),0.01)
    if s0.is_empty: continue
    g=s0
    nm=REN.get(n,n)
    c=g.representative_point()
    feats.append({'type':'Feature','properties':{'n':nm,'id':ids.get(n),'c':[round(c.x,2),round(c.y,2)]},'geometry':mapping(g)})
# a territory sharing its sovereign's ISO number (Indian Ocean Ter. = 036) gets no id; the bigger shape keeps it
from collections import Counter
dup=Counter(f['properties']['id'] for f in feats if f['properties']['id'])
for i in [k for k,v in dup.items() if v>1]:
    fs=sorted([f for f in feats if f['properties']['id']==i],key=lambda f:-shape(f['geometry']).area)
    for f in fs[1:]: f['properties']['id']=None
out={'type':'FeatureCollection','features':feats}
s=json.dumps(out,separators=(',',':'))
open(OUT,'w',encoding='utf-8').write(s)
print(len(feats), len(s)//1024,'KB')

