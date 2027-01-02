# Ham Contest Map - mappe dei QSO Party canadesi (v1.2.5). Strumento di sviluppo.
# Fonti: canadamaps (github.com/pachadotdev/canadamaps, Apache-2.0, dati Statistics Canada OGL-Canada)
#        Open North represent-canada-data (FED_CA_2023_EN, Elections Canada, OGL-Canada); Natural Earth.
import json,sys,re,difflib,unicodedata
sys.path.insert(0,'/home/claude/src21/1_Repository/HamContestMap/tools')
sys.path.insert(0,'.')
import build_qp as B, topo_decode as topo, shapefile
from pyproj import Transformer
WEB='/home/claude/src21/1_Repository/HamContestMap/web'
a1=[f for f in json.load(open('/tmp/ne/ne_10m_admin_1_states_provinces.geojson',encoding='utf-8'))['features'] if f['properties']['adm0_a3'] in('USA','CAN')]
a0={f['properties']['ADM0_A3']:f for f in json.load(open('/tmp/ne/ne0_10m.geojson',encoding='utf-8'))['features']}
a0.pop('CAN',None)
def norm(s): s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower(); return re.sub(r'[^a-z]','',s)
def write_src(mid,src):
    p=f'{WEB}/maps/{mid}.json'; m=json.load(open(p,encoding='utf-8')); m['source']=src
    json.dump(m,open(p,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
CD=topo.load('/tmp/geo/canadamaps/data_topojson/census_divisions.topojson')
ER=topo.load('/tmp/geo/canadamaps/data_topojson/economic_regions.topojson')
SRC_CD='Statistics Canada census divisions 2021 (Open Government Licence - Canada), simplified by canadamaps (Apache-2.0)'
# ---- Atlantic
AC={12:"ANP Annapolis,ATG Antigonish,CBR Cape Breton,COL Colchester,CMB Cumberland,DIG Digby,GUY Guysborough,HRM Halifax,HNT Hants,INV Inverness,KGS Kings,LUN Lunenburg,PIC Pictou,QNS Queens,RIC Richmond,SHL Shelburne,VIC Victoria,YAR Yarmouth",
    13:"ALB Albert,CAR Carleton,CHA Charlotte,GLO Gloucester,KEN Kent,KGS Kings,MAD Madawaska,NOR Northumberland,QNS Queens,RES Restigouche,SJC Saint John,SUN Sunbury,VIC Victoria,WES Westmorland,YOR York",
    11:"KGS Kings,QNS Queens,PRN Prince"}
PRE={12:'NS',13:'NB',11:'PE'}
NL=['ASJ Avalon Peninsula-St. John\'s','BMT Burin Peninsula-Marystown','SCB South Coast-Channel-Port aux Basques','SGS St. George\'s-Stephenville','HCB Humber District-Corner Brook','GFW Central Newfoundland-Grand Falls-Windsor','BTC Bonavista/Trinity-Clarenville','NDL Notre Dame Bay-Lewisporte','NSA Northern Peninsula-St. Anthony','LGB Labrador-Happy Valley-Goose Bay','LNN Nunatsiavut-Nain']
feats=[]
for f in CD:
    p=f['properties']; pr=p['pruid']
    if pr in AC:
        d={n.split(' ',1)[1]:n.split(' ',1)[0] for n in AC[pr].split(',')}
        c=d[p['cdname']]; feats.append((PRE[pr]+c, p['cdname']+' ('+PRE[pr]+')', f['geometry']))
    elif pr==10:
        i=int(p['cdname'].split()[-1])-1; c,n=NL[i].split(' ',1); feats.append(('NL'+c,n+' (NL)',f['geometry']))
assert len(feats)==47,len(feats)
print(B.build('acqp',feats,a1,a0,['NS','NB','PE','NL'],WEB)); write_src('qp_acqp',SRC_CD)
# ---- Ontario
ONC={'Stormont, Dundas and Glengarry':'SDG','Prescott and Russell':'PRU','Ottawa':'OTT','Leeds and Grenville':'LGR','Lanark':'LAN','Frontenac':'FRO','Lennox and Addington':'LXA','Hastings':'HAS','Prince Edward':'PED','Northumberland':'NOR','Peterborough':'PET','Kawartha Lakes':'KAW','Durham':'DUR','York':'YRK','Toronto':'TOR','Peel':'PEL','Dufferin':'DUF','Wellington':'WEL','Halton':'HTN','Hamilton':'HAM','Niagara':'NIA','Haldimand-Norfolk':'HAL','Brant':'BRA','Waterloo':'WAT','Perth':'PER','Oxford':'OXF','Elgin':'ELG','Chatham-Kent':'CHK','Essex':'ESX','Lambton':'LAM','Middlesex':'MSX','Huron':'HUR','Bruce':'BRU','Grey':'GRY','Simcoe':'SIM','Muskoka':'MUS','Haliburton':'HLB','Renfrew':'REN','Nipissing':'NIP','Parry Sound':'PSD','Manitoulin':'MAN','Sudbury':'SUD','Greater Sudbury / Grand Sudbury':'SUD','Timiskaming':'TIM','Cochrane':'COC','Algoma':'ALG','Thunder Bay':'TBY','Rainy River':'RAI','Kenora':'KEN'}
NAMES={'HAL':'Haldimand / Norfolk','BRA':'Brant / Brantford','SUD':'Sudbury'}
feats=[(ONC[f['properties']['cdname']],NAMES.get(ONC[f['properties']['cdname']],f['properties']['cdname']),f['geometry']) for f in CD if f['properties']['pruid']==35]
print(B.build('onqp',feats,a1,a0,['ON'],WEB)); write_src('qp_onqp',SRC_CD)
# ---- Quebec
QC={2415:'BSA',2475:'SLS',2420:'QUE',2470:'MAU',2430:'ETE',2440:'MTL',2460:'OTS',2465:'ATE',2480:'CND',2490:'NDQ',2410:'GIM',2425:'CAS',2445:'LVL',2450:'LDE',2455:'LNS',2435:'MEE',2433:'CDQ'}
feats=[(QC[f['properties']['eruid']],f['properties']['ername'].replace(' - ','–'),f['geometry']) for f in ER if f['properties']['eruid'] in QC]
assert len(feats)==17
print(B.build('qcqp',feats,a1,a0,['QC'],WEB)); write_src('qp_qcqp','Statistics Canada economic regions 2021 = Quebec administrative regions (Open Government Licence - Canada), simplified by canadamaps (Apache-2.0)')
# ---- FED 2023
r=shapefile.Reader('/tmp/geo/rcd/boundaries/ocd-division/country:ca/2023/FED_CA_2023_EN')
tr=Transformer.from_crs(r.shapeRecords and open('/tmp/geo/rcd/boundaries/ocd-division/country:ca/2023/FED_CA_2023_EN.prj').read(),'EPSG:4326',always_xy=True)
FED={}
for sr in r.iterShapeRecords():
    num,name=sr.record[0],sr.record[1]; pr=num//1000
    if pr not in(46,47,48,59): continue
    s=sr.shape; parts=list(s.parts)+[len(s.points)]; rings=[]
    for i in range(len(parts)-1):
        pts=s.points[parts[i]:parts[i+1]]
        xs,ys=tr.transform([p[0] for p in pts],[p[1] for p in pts]); rings.append(list(zip(xs,ys)))
    FED[num]=(name,{'type':'MultiPolygon','coordinates':[[rg] for rg in rings]})
def match(codes,pr):
    cand={norm(FED[k][0]):k for k in FED if k//1000==pr}; out=[];used=set()
    for c,n in codes:
        k=cand.get(norm(n)) or cand[difflib.get_close_matches(norm(n),cand,1,0.6)[0]]
        assert k not in used,(c,n); used.add(k); out.append((c,FED[k][0].replace('—','–'),FED[k][1]))
        if norm(n)!=norm(FED[k][0]): print('  fuzzy',c,n,'->',FED[k][0])
    assert len(used)==len(cand),(pr,len(used),len(cand)); return out
BC=[l.split(' = ') for l in """ASL = Abbotsford-South Langley
BNS = Burnaby North-Seymour
BUC = Burnaby Central
CHP = Chilliwack-Hope
CKS = Columbia-Kootenay-Southern Rockies
CLC = Cloverdale-Langley City
CML = Cowichan-Malahat-Langford
COA = Courtenay-Alberni
CPC = Coquitlam-Port Coquitlam
CPG = Cariboo-Prince George
DEL = Delta
ESQ = Esquimalt-Saanich-Sooke
FPK = Fleetwood-Port Kells
KEL = Kelowna
KSC = Kamloops-Shuswap-Central Rockies
KTN = Kamloops-Thompson-Nicola
LTF = Langley Township-Fraser Heights
MMA = Mission-Matsqui-Abbotsford
NAL = Nanaimo-Ladysmith
NBM = New Westminster-Burnaby-Maillardville
NPR = North Island-Powell River
NVC = North Vancouver-Capilano
OSK = Okanagan Lake West-South Kelowna
PMC = Port Moody-Coquitlam
PMM = Pitt Meadows-Maple Ridge
PPN = Prince George-Peace River-Northern Rockies
RCM = Richmond Centre-Marpole
RES = Richmond East-Steveston
SBV = Skeena-Bulkley Valley
SGI = Saanich-Gulf Islands
SSW = Similkameen-South Okanagan-West Kootenay
SUC = Surrey Centre
SUN = Surrey Newton
SWR = South Surrey-White Rock
VAC = Vancouver Centre
VAE = Vancouver East
VAG = Vancouver Granville
VAK = Vancouver Kingsway
VAQ = Vancouver Quadra
VIC = Victoria
VLM = Vernon-Lake Country-Monashee
VSB = Vancouver Fraserview-South Burnaby
WVS = West Vancouver-Sunshine Coast-Sea to Sky Country""".split('\n')]
SRC_FED='Elections Canada, Federal Electoral Districts 2023 Representation Order (Open Government Licence - Canada), via Open North represent-canada-data'
print(B.build('bcqp',match(BC,59),a1,a0,['BC'],WEB)); write_src('qp_bcqp',SRC_FED)
AB="AIR Airdrie-Cochrane,BAT Battle River-Crowfoot,BOW Bow River,CCE Calgary Centre,CCO Calgary Confederation,CCF Calgary Crowfoot,CET Calgary East,CHE Calgary Heritage,CMC Calgary McKnight,CMI Calgary Midnapore,CNH Calgary Nose Hill,CSH Calgary Shepard,CSG Calgary Signal Hill,CSK Calgary Skyview,EDC Edmonton Centre,EGA Edmonton Gateway,EDG Edmonton Griesbach,EDM Edmonton Manning,ENW Edmonton Northwest,ERV Edmonton Riverbend,ESE Edmonton Southeast,EST Edmonton Strathcona,EDW Edmonton West,FTH Foothills,FTM Fort McMurray-Cold Lake,GPR Grande Prairie,LAK Lakeland,LWT Leduc-Wetaskiwin,LTH Lethbridge,MED Medicine Hat-Cardston-Warner,PRK Parkland,PRW Peace River-Westlock,PON Ponoka-Didsbury,RED Red Deer,SPK Sherwood Park-Fort Saskatchewan,STS St. Albert-Sturgeon River,YEL Yellowhead"
SK="BLM Battlefords-Lloydminster-Meadow Lake,CAR Carlton Trail-Eagle Creek,DES Desnethe-Missinippi-Churchill River,MOO Moose Jaw-Lake Centre-Lanigan,PRI Prince Albert,RGL Regina-Lewvan,RGQ Regina-Qu'Appelle,RGW Regina-Wascana,SKS Saskatoon South,SKU Saskatoon-University,SKW Saskatoon West,SOU Souris-Moose Mountain,SGK Swift Current-Grasslands-Kindersley,YOR Yorkton-Melville"
MB="BRA Brandon-Souris,CHU Churchill-Keewatinook Aski,ELM Elmwood-Transcona,KIL Kildonan-St. Paul,POR Portage-Lisgar,PRO Provencher,RDM Riding Mountain,STB Saint Boniface-Saint Vital,SEL Selkirk-Interlake-Eastman,WPC Winnipeg Centre,WPN Winnipeg North,WPS Winnipeg South,WSC Winnipeg South Centre,WWT Winnipeg West"
sp=lambda s:[x.split(' ',1) for x in s.split(',')]
cp=match(sp(AB),48)+match(sp(SK),47)+match(sp(MB),46)
print(B.build('cpqp',cp,a1,a0,['AB','SK','MB'],WEB)); write_src('qp_cpqp',SRC_FED)
