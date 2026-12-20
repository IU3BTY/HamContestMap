"""Ham Contest Map v1.2.1 - mappa itsez.json (ARI Sezioni: un punto per ogni sezione ARI).
Passi: 1) proiezione della mappa it.json ricavata confrontando i centri delle province con Natural Earth
(trasformazione affine lon / lat Mercatore, errore medio 0,3 px); 2) coordinate della citta di ogni sezione da
GeoNames (pacchetto geonamescache, CC BY 4.0), con alcuni nomi corretti a mano (OVR); 3) punti che si toccano
allontanati di pochi pixel. Richiede: pip install geonamescache shapely numpy; /tmp/ne con Natural Earth 10m admin_1.
Esegui i tre blocchi in ordine (fit, geo, build)."""
# ---- fit ----
import json,re,math
import numpy as np
from shapely.geometry import shape, Polygon
from shapely.ops import unary_union
def rings(d):
    toks=re.findall(r'[mzMZ]|-?\d+(?:\.\d+)?',d); out=[]; cur=None; x=y=0; sx=sy=0; i=0; cmd=None; first=True
    while i<len(toks):
        t=toks[i]
        if t in 'mM':
            cmd='m'; i+=1; dx=float(toks[i]); dy=float(toks[i+1]); i+=2
            x+=dx; y+=dy; sx,sy=x,y; cur=[(x,y)]; out.append(cur); continue
        if t in 'zZ':
            x,y=sx,sy; i+=1; continue
        dx=float(toks[i]); dy=float(toks[i+1]); i+=2; x+=dx; y+=dy; cur.append((x,y))
    return out
def centroid_map(d):
    ps=[Polygon(r).buffer(0) for r in rings(d) if len(r)>=3]
    u=unary_union(ps); c=u.centroid; return c.x/4, c.y/4
m=json.load(open('/home/claude/src21/1_Repository/HamContestMap/web/maps/it.json'))
fs=json.load(open('/tmp/ne/ne_10m_admin_1_states_provinces.geojson'))['features']
geo={}
for f in fs:
    p=f['properties']
    if p['iso_a2']!='IT': continue
    code=p['iso_3166_2'].split('-')[1]
    geo.setdefault(code,[]).append(shape(f['geometry']).buffer(0))
A=[];B=[];codes=[]
merc=lambda lat: math.degrees(math.log(math.tan(math.pi/4+math.radians(lat)/2)))
for c,s in m['shapes'].items():
    if c not in geo: continue
    g=unary_union(geo[c]).centroid
    mx,my=centroid_map(s['d'])
    A.append([g.x, merc(g.y), 1]); B.append([mx,my]); codes.append(c)
A=np.array(A);B=np.array(B)
X,res,_,_=np.linalg.lstsq(A,B,rcond=None)
err=np.linalg.norm(A@X-B,axis=1)
print(len(codes),'mean err px',err.mean().round(2),'max',err.max().round(2),codes[int(err.argmax())])
print([ (codes[i],round(err[i],1)) for i in np.argsort(-err)[:8]])
json.dump(X.tolist(),open('/tmp/sez/affine.json','w'))
# ---- geo ----
import json,unicodedata,re
import geonamescache
gc=geonamescache.GeonamesCache(min_city_population=500)
cities=[v for v in gc.get_cities().values() if v['countrycode']=='IT']
def norm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=s.replace("'"," ").replace("-"," ")
    return re.sub(r'\s+',' ',s).strip()
idx={}
for c in cities:
    for n in [c['name']]+[a for a in c.get('alternatenames',[]) if a]:
        k=norm(n)
        if k not in idx or c['population']>idx[k]['population']: idx[k]=c
P=json.load(open('/home/claude/src21/1_Repository/HamContestMap/web/profiles.json'))['profiles']
p=[x for x in P if x['id']=='arisez'][0]
OVR={"C14":"Sorrento","K06":"Locri","F10":"Aulla","F12":"San Marcello Pistoiese","F25":"Montevarchi","F31":"Montepulciano",
"F30":"Viareggio","R02":"Tarquinia","R04":"Formia","R06":"Marino","R07":"Alatri","R10":"Albano Laziale","R21":"Sora",
"L30":"Breno","G11":"Cairo Montenotte","W04":"Arzignano","W15":"Asolo","W07":"Pieve di Cadore","S02":"Tortoli",
"A09":"Vasto","M05":"Fermo","L05":"Broni","G02":"Albenga","F02":"Altopascio","N06":"Primiero San Martino di Castrozza",
"M09":"San Benedetto del Tronto","E09":"Forli","P19":"Mondovi","U02":"Citta di Castello","W19":"San Dona di Piave",
"C15":"Pomigliano d'Arco","T12":"Santa Teresa di Riva","C11":"Ischia","C05":"Capri","C21":"Procida","F13":"Montecatini Terme",
"S05":"Olbia","P31":"Trivero","L25":"San Felice del Benaco","W08":"Camponogara","W12":"Marcon","W09":"Castelmassa",
"R14":"Monterosi","P05":"Alpignano","P27":"Rivarolo Canavese","L27":"Settimo Milanese","L23":"Peschiera Borromeo","L18":"Lomazzo","L15":"Limbiate",
"C10":"Mugnano di Napoli","C13":"Palma Campania","J07":"Cassano delle Murge","J08":"Castellana Grotte","F22":"Santa Maria a Monte","F21":"San Vincenzo",
"V04":"Manzano","V07":"San Daniele del Friuli","W02":"Abano Terme","W20":"San Martino Buon Albergo","E04":"Casalecchio di Reno","N03":"Brunico","W13":"Mestre"}
out={};miss=[]
for code,name in p['extras'].items():
    q=OVR.get(code,name)
    cands=[q]+[x.strip() for x in re.split(r' - | e ',q)]
    c=None
    for t in cands:
        c=idx.get(norm(t))
        if c: break
    if not c: miss.append((code,name)); continue
    out[code]=(c['longitude'],c['latitude'],c['name'])
print(len(out),'miss',miss)
json.dump(out,open('/tmp/sez/coords.json','w'),ensure_ascii=False)
# ---- build ----
import json,math,re,sys
import numpy as np
from shapely.geometry import shape, Point
from shapely.ops import unary_union
sys.path.insert(0,'/tmp/sez'); 
X=np.array(json.load(open('/tmp/sez/affine.json')))
merc=lambda lat: math.degrees(math.log(math.tan(math.pi/4+math.radians(lat)/2)))
co=json.load(open('/tmp/sez/coords.json'))
co.update({"F11":[10.142,44.035,"Massa"],"J11":[16.42,40.818,"Gravina in Puglia"],"L23":[9.313,45.444,"Peschiera Borromeo"],"N06":[11.829,46.176,"Primiero"]})
P=json.load(open('/home/claude/src21/1_Repository/HamContestMap/web/profiles.json'))['profiles']
p=[x for x in P if x['id']=='arisez'][0]
groups=p.get('groups') or p['zones']['groups']; names=p.get('extras') or p['zones']['extras']
fs=json.load(open('/tmp/ne/ne_10m_admin_1_states_provinces.geojson'))['features']
geo={}
for f in fs:
    q=f['properties']
    if q['iso_a2']=='IT': geo.setdefault(q['iso_3166_2'].split('-')[1],[]).append(shape(f['geometry']).buffer(0))
geo={k:unary_union(v) for k,v in geo.items()}
alias={'SU':['SU','CI','VS'],'OG':['OG','NU'],'OT':['OT','SS']}
bad=[]
for c,(lon,lat,n) in co.items():
    pv=groups[c]; ok=any(k in geo and geo[k].buffer(0.03).contains(Point(lon,lat)) for k in alias.get(pv,[pv]))
    if not ok:
        inside=[k for k,g in geo.items() if g.contains(Point(lon,lat))]
        bad.append((c,names[c],n,pv,inside))
print('fuori provincia:',bad)

# --- mappa itsez: sezioni come punti, province come sfondo ---
m=json.load(open('/home/claude/src21/1_Repository/HamContestMap/web/maps/it.json'))
codes=sorted(co)
P0=np.array([ (np.array([co[c][0], merc(co[c][1]), 1.0])@X) for c in codes ])
Q=P0.copy(); D=6.6; R=2.7
for it in range(400):
    moved=0
    for i in range(len(Q)):
        d=Q-Q[i]; dist=np.hypot(d[:,0],d[:,1]); dist[i]=1e9
        close=np.where(dist<D)[0]
        for j in close:
            v=Q[j]-Q[i]; L=max(np.hypot(*v),1e-3); push=(D-L)/2*v/L
            Q[i]-=push*0.5; Q[j]+=push*0.5; moved+=1
    Q+= (P0-Q)*0.02
    if not moved: break
disp=np.hypot(*(Q-P0).T); print('spostamento medio px',disp.mean().round(1),'max',disp.max().round(1),codes[int(disp.argmax())],'iter',it)
shapes={}
for c,(x,y) in zip(codes,Q):
    X4,Y4,r=x*4,y*4,R*4
    shapes[c]={"d":f"M{X4-r:.0f} {Y4:.0f}a{r:.0f} {r:.0f} 0 1 0 {2*r:.0f} 0a{r:.0f} {r:.0f} 0 1 0 {-2*r:.0f} 0z","label":[round(x,1),round(y-R-1.2,1)]}
fore=dict(m['foreign']); fore.update({k:{"d":v['d']} for k,v in m['shapes'].items()})
out={"shapes":shapes,"names":{c:f"{names[c]} ({groups[c]})" for c in codes},"foreign":fore,"viewBox":m['viewBox'],"labelScale":0.42,
     "source":m.get('source','')+"; sezioni ARI: posizione della citta' della sezione (GeoNames, CC BY 4.0), spostata di poco dove i punti si sovrappongono"}
json.dump(out,open('/home/claude/src21/1_Repository/HamContestMap/web/maps/itsez.json','w'),ensure_ascii=False,separators=(",",":"))
print('itsez',len(shapes))
