# Ham Contest Map - mappa del Hawaii QSO Party (v1.2.5). Strumento di sviluppo.
# Fonte: US Census Bureau ZCTA 2010 (pubblico dominio), via github.com/OpenDataDE/State-zip-code-GeoJSON.
# I 14 distretti del HIQP sono gruppi di codici ZIP (hawaiiqsoparty.org/mult-map).
import json,sys
sys.path.insert(0,'.')
import build_qp as B
WEB=sys.argv[2] if len(sys.argv)>2 else '../web'
Z=json.load(open(sys.argv[1]))['features']
G={'KOH':'96719 96755 96727 96775 96743 96738 96776','HIL':'96774 96764 96780 96728 96773 96710 96783 96781 96720 96749',
   'KON':'96740 96725 96750 96726 96704','VOL':'96771 96760 96785 96778 96718 96777 96772 96737',
   'LHN':'96712 96791 96792 96786 96857 96789 96707','WHN':'96731 96762 96717 96730 96744 96863 96734 96795',
   'PRL':'96797 96782 96701 96861 96860 96818 96706 96853 96862','HON':'96819 96817 96813 96822 96844 96814 96815 96816 96821 96825 96858',
   'KAL':'96742','MOL':'96729 96757 96748 96770','LNI':'96763','MAU':'96761 96793 96732 96779 96708 96768 96753 96713 96790',
   'KAU':'96754 96722 96746 96796 96752 96716 96769 96766 96741 96747 96705 96756'}
NAMES={'HIL':'Hilo','KOH':'Kohala','KON':'Kona','VOL':'Volcano Park','HON':'Honolulu','LHN':'Leeward','PRL':'Pearl Harbor Area','WHN':'Windward',
       'KAL':'Kalawao','LNI':'Lanaʻi','MAU':'Maui','MOL':'Molokaʻi','KAU':'Kauaʻi','NII':'Niʻihau'}
z2={z:c for c,l in G.items() for z in l.split()}
def polys(g): return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
def cen(p): r=p[0]; return (sum(x for x,y in r)/len(r), sum(y for x,y in r)/len(r))
known=[(cen(p),z2[f['properties']['ZCTA5CE10']]) for f in Z if f['properties']['ZCTA5CE10'] in z2 for p in polys(f['geometry'])]
parts={c:[] for c in NAMES}
for f in Z:
    z=f['properties']['ZCTA5CE10']
    for p in polys(f['geometry']):
        cx,cy=cen(p)
        if cx<-160.0 and cy<22.1: c='NII'
        elif z in z2: c=z2[z]
        else: c=min(known,key=lambda k:(k[0][0]-cx)**2+(k[0][1]-cy)**2)[1]
        parts[c].append(p)
# unisce gli ZIP di ogni distretto e riempie le zone senza ZIP (es. Mauna Kea) con il distretto piu' vicino
from shapely.geometry import shape, mapping, MultiPoint, Polygon
from shapely.ops import unary_union, voronoi_diagram
R={c:unary_union([Polygon(p[0],p[1:]).buffer(0) for p in parts[c]]) for c in NAMES}
isl=unary_union([shape(f['geometry']) for f in json.load(open('/tmp/ne/ne_10m_admin_2_counties.geojson',encoding='utf-8'))['features'] if f['properties'].get('REGION')=='HI' or str(f['properties'].get('CODE_LOCAL','')).startswith('15')]).buffer(0)
gap=isl.difference(unary_union(list(R.values())).buffer(0.002))
pts=[];lab=[]
for c,g in R.items():
    b=g.boundary; n=max(20,int(b.length/0.01))
    for i in range(n): q=b.interpolate(i/n,normalized=True); pts.append(q); lab.append(c)
vd=voronoi_diagram(MultiPoint(pts),envelope=isl.envelope.buffer(1))
from shapely.strtree import STRtree
tree=STRtree(pts); cell={c:[] for c in NAMES}
for v in vd.geoms:
    hit=tree.query(v,predicate='contains')
    if len(hit): cell[lab[hit[0]]].append(v)
def fill(g):
    gs=getattr(g,'geoms',[g]); return unary_union([Polygon(x.exterior) for x in gs if x.area>0])
feats=[]
for c in NAMES:
    g=unary_union([R[c],gap.intersection(unary_union(cell[c]))]).buffer(0.0015).buffer(-0.0015)
    g=fill(g)
    feats.append((c,NAMES[c],mapping(g)))
a1=[f for f in json.load(open('/tmp/ne/ne_10m_admin_1_states_provinces.geojson',encoding='utf-8'))['features'] if f['properties']['adm0_a3']=='USA']
print(B.build('hiqp',feats,a1,{}, ['HI'],WEB))
p=f'{WEB}/maps/qp_hiqp.json'; m=json.load(open(p,encoding='utf-8'))
m['source']='US Census Bureau ZCTA 2010 (public domain), grouped into the 14 Hawaii QSO Party districts (hawaiiqsoparty.org)'
json.dump(m,open(p,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
