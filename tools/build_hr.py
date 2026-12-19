"""
Ham Contest Map - mappa delle zone targa croate per il 9A DX Contest (web/maps/hr.json), v1.1.1.

Strumento di sviluppo: serve solo per rigenerare la mappa.
Fonti:
  - elenco ufficiale aree di registrazione -> comuni: Narodne novine 130/2017, Prilog 1 (tools/hr_plates.json)
  - confini: geoBoundaries gbOpen HRV ADM0 / ADM1 / ADM2 (OpenStreetMap, ODbL) e ADM0 semplificati di
    SVN HUN SRB BIH MNE ITA, scaricati come adm0.geojson, adm1.geojson, adm2.geojson, <ISO3>.geojson
Metodo: i comuni vengono disegnati su una griglia (~250 m) col codice della loro targa; i comuni assenti
nei dati prendono il codice della zona piu' vicina nella stessa contea; poi ogni zona viene ricavata
come contorno e semplificata con build_maps.build_custom.
Uso:  cd <cartella con i geojson> && python build_hr.py <percorso>/web/maps
"""
import json,unicodedata,re,math,numpy as np,cv2
from scipy import ndimage
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__))
P=json.load(open(os.path.join(HERE,'hr_plates.json'),encoding='utf-8')); g=json.load(open('adm2.geojson'))['features']; a0=json.load(open('adm0.geojson'))['features']
def norm(s):
    s=re.sub(r'^(Grad|Općina|Opicina|Otok)\s+','',s.strip()); s=s.replace(' - ','-').replace('-',' ').lower()
    s=unicodedata.normalize('NFKD',s.replace('đ','dj')); return re.sub(r'\s+',' ',''.join(c for c in s if not unicodedata.combining(c)))
ALIAS={'hvratska dubica':'hrvatska dubica','muter kornati':'murter kornati','veliki pisanica':'velika pisanica','barilovic':'barilovici',
       'magdenovac':'magadenovac','donji kukuzari':'donji kukuruzari','skabrnja':'skabrnje','ivanic grad':'ivanic grad'}
ISL={'RI':['ilovik','vele orjule','susak','losinj','vele srakane','unije','zeca','krk','plavnik','cres'],
     'SI':['kurba vela','vela smokvica','lavsa','piskera','leveraka','arta vela','kornat','zut','sit']}
EXTRA={'ZU':['gunja','vrbanja']}
name2code={}
for c,L in P.items():
    for n in L: name2code.setdefault(norm(n),[]).append(c)
for c,L in ISL.items():
    for n in L: name2code.setdefault(n,[]).append(c)
for c,L in EXTRA.items():
    for n in L: name2code.setdefault(n,[]).append(c)
LON0,LAT0,LON1,LAT1=13.2,42.2,19.6,46.7; K=math.cos(math.radians(44.5)); DX=0.0035; DY=DX*K
Wd=int((LON1-LON0)/DX); Hd=int((LAT1-LAT0)/DY)
def topx(r): return np.array([[(x-LON0)/DX,(LAT1-y)/DY] for x,y in r],np.float64)
def polys(geom):
    if geom['type']=='Polygon': return [geom['coordinates']]
    return geom['coordinates']
def fill(img,geom,val):
    for poly in polys(geom):
        pts=[np.round(topx(r)*4).astype(np.int32) for r in poly]
        cv2.fillPoly(img,[pts[0]],val,lineType=cv2.LINE_8,shift=2)
        for h in pts[1:]: cv2.fillPoly(img,[h],0,shift=2)
codes=sorted(P); cid={c:i+1 for i,c in enumerate(codes)}
lab=np.zeros((Hd,Wd),np.uint8); amb=[]; unk=[]
cent={}
for f in g:
    k=norm(f['properties']['shapeName']); k=ALIAS.get(k,k); cs=name2code.get(k)
    if not cs: unk.append(f['properties']['shapeName']); continue
    if len(cs)>1: amb.append((f,cs)); continue
    fill(lab,f['geometry'],cid[cs[0]])
# baricentri per risolvere i nomi doppi (Otok, Privlaka, Novigrad, Sveta Nedelja)
for c in codes:
    ys,xs=np.nonzero(lab==cid[c]); cent[c]=(xs.mean(),ys.mean())
for f,cs in amb:
    pts=np.concatenate([topx(p[0]) for p in polys(f['geometry'])]); cx,cy=pts.mean(0)
    best=min(cs,key=lambda c:(cent[c][0]-cx)**2+(cent[c][1]-cy)**2); fill(lab,f['geometry'],cid[best])
    print('dup',f['properties']['shapeName'],'->',best)
print('unknown features:',unk)
mask=np.zeros((Hd,Wd),np.uint8)
for f in a0: fill(mask,f['geometry'],1)
print('mask px',mask.sum(),'labelled px',(lab>0).sum(),'labelled outside mask',((lab>0)&(mask==0)).sum())
a1=json.load(open('adm1.geojson'))['features']
cty=np.zeros((Hd,Wd),np.uint8)
for i,f in enumerate(a1): fill(cty,f['geometry'],i+1)
cty[mask==0]=0
# contee ammesse per ogni targa: quelle dove ha almeno il 3% dei suoi pixel
allowed={}
for c in codes:
    m=(lab==cid[c]); tot=m.sum(); vals,cnt=np.unique(cty[m],return_counts=True)
    allowed[cid[c]]=set(int(v) for v,n in zip(vals,cnt) if v and n>0.03*tot)
bad=np.zeros_like(lab,bool)
for v,al in allowed.items(): bad|=(lab==v)&~np.isin(cty,list(al))&(cty>0)
print('pixel fuori contea rimossi',bad.sum()); lab[bad]=0
for k,c in enumerate(codes): print(c,[a1[i-1]['properties']['shapeName'] for i in sorted(allowed[cid[c]])],end='; ')
print()
# riempimento per contea: solo targhe ammesse in quella contea
full=np.zeros_like(lab)
for i in range(1,len(a1)+1):
    cm=(cty==i); al=[v for v,a in allowed.items() if i in a]
    src=np.where(cm&np.isin(lab,al),lab,0)
    if not src.any(): continue
    d,(iy,ix)=ndimage.distance_transform_edt(src==0,return_indices=True)
    full[cm]=src[iy,ix][cm]
rest=(mask==1)&(full==0)
if rest.any():
    d,(iy,ix)=ndimage.distance_transform_edt(full==0,return_indices=True); full[rest]=full[iy,ix][rest]
lab0=lab

# correzioni a mano dove i confini OSM sono vecchi (comune di ~19.5 km2, contea di Bjelovar):
# Zrinski Topolovac (46.033N 16.717E), Kriz Gornji (46.047N 16.749E), Jakopovac (46.024N 16.772E) -> BJ
FIX=[('BJ',46.035,16.745,2.6)]
for code,la,lo,rkm in FIX:
    cx=(lo-LON0)/DX; cy=(LAT1-la)/DY; r=rkm/(DX*K*111.32)
    yy,xx=np.ogrid[:Hd,:Wd]; disk=((xx-cx)**2+(yy-cy)**2<=r*r)&(mask==1)
    full[disk]=cid[code]; print('fix',code,int(disk.sum()),'px')
full[mask==0]=0
# togli dalla maschera i pixel isolati (rumore) e riempi buchi piccoli
np.save('full.npy',full); json.dump({'codes':codes,'LON0':LON0,'LAT1':LAT1,'DX':DX,'DY':DY},open('grid.json','w'))
filled=((lab==0)&(mask==1)).sum(); print('filled px',filled, 'of', mask.sum())
# anteprima
rng=np.random.default_rng(3); pal=np.vstack([[30,22,16],rng.integers(60,255,(len(codes),3))]).astype(np.uint8)
img=pal[full]; img[(lab==0)&(mask==1)]=(img[(lab==0)&(mask==1)]*0.5).astype(np.uint8)
edges=cv2.Canny(full,0,0)>0; img[edges]=(255,255,255)
for c in codes:
    ys,xs=np.nonzero(full==cid[c]); cv2.putText(img,c,(int(np.median(xs))-10,int(np.median(ys))+5),cv2.FONT_HERSHEY_SIMPLEX,0.5,(0,0,0),2); cv2.putText(img,c,(int(np.median(xs))-10,int(np.median(ys))+5),cv2.FONT_HERSHEY_SIMPLEX,0.5,(255,255,255),1)
cv2.imwrite('hr_preview.png',img)

# ---------------------------------------------------------------- vettori
OUT=sys.argv[1] if len(sys.argv)>1 else '.'
sys.path.insert(0,HERE)
import build_maps as B
G=json.load(open('grid.json')); codes=G['codes']; full=np.load('full.npy')
NAMES={'BJ':'Bjelovar','BM':'Beli Manastir','CK':'Čakovec','DA':'Daruvar','DE':'Delnice','DU':'Dubrovnik','DJ':'Đakovo','GS':'Gospić','IM':'Imotski',
'KA':'Karlovac','KC':'Koprivnica','KR':'Krapina','KT':'Kutina','KZ':'Križevci','MA':'Makarska','NA':'Našice','NG':'Nova Gradiška','OG':'Ogulin',
'OS':'Osijek','PU':'Pula','PZ':'Požega','RI':'Rijeka','SB':'Slavonski Brod','SK':'Sisak','SL':'Slatina','ST':'Split','SI':'Šibenik','VK':'Vinkovci',
'VT':'Virovitica','VU':'Vukovar','VZ':'Varaždin','ZD':'Zadar','ZG':'Zagreb','ZU':'Županja'}
assert set(NAMES)==set(codes)
def ll(pts): return [[G['LON0']+(x+0.5)*G['DX'], G['LAT1']-(y+0.5)*G['DY']] for x,y in pts]
feats=[]
for i,c in enumerate(codes):
    m=((full==i+1)*255).astype(np.uint8)
    cs,hier=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    polys=[]
    for j,ct in enumerate(cs):
        if hier[0][j][3]!=-1: continue
        ring=ll(ct[:,0,:].tolist()); ring.append(ring[0])
        holes=[]
        k=hier[0][j][2]
        while k!=-1:
            h=ll(cs[k][:,0,:].tolist()); h.append(h[0]); holes.append(h); k=hier[0][k][0]
        polys.append([ring]+holes)
    feats.append({'properties':{'iso_3166_2':'X-'+c,'name':NAMES[c]},'geometry':{'type':'MultiPolygon','coordinates':polys}})
a0={}
for iso in ('SVN','BIH','SRB','HUN','MNE','ITA'):
    f=json.load(open(f'{iso}.geojson'))['features'][0]; a0[iso]={'geometry':f['geometry']}
k=math.cos(math.radians(44.5))
B.build_custom(feats,a0,'hr',{'X-'+c:c for c in codes},NAMES,lambda lon,lat:(lon*k,lat),['SVN','HUN','SRB','BIH','MNE','ITA'],0.0035,0.0012,OUT)
d=json.load(open(os.path.join(OUT,'hr.json'))); d['source']='OpenStreetMap contributors (ODbL) via geoBoundaries; registration areas per NN 130/2017'
json.dump(d,open(os.path.join(OUT,'hr.json'),'w'),ensure_ascii=False,separators=(',',':'))
import os; print(os.path.getsize(os.path.join(OUT,'hr.json')))
