import json,sys
def load(path):
    t=json.load(open(path)); arcs=t['arcs']; tr=t.get('transform')
    if tr:
        sx,sy=tr['scale']; tx,ty=tr['translate']; A=[]
        for a in arcs:
            x=y=0; r=[]
            for p in a: x+=p[0]; y+=p[1]; r.append((x*sx+tx,y*sy+ty))
            A.append(r)
        arcs=A
    def arc(i): return arcs[i] if i>=0 else arcs[~i][::-1]
    def ring(ix):
        r=[]
        for i in ix:
            a=arc(i); r.extend(a if not r else a[1:])
        return r
    out=[]
    o=list(t['objects'].values())[0]
    for g in o['geometries']:
        if g['type']=='Polygon': geom={'type':'Polygon','coordinates':[ring(x) for x in g['arcs']]}
        elif g['type']=='MultiPolygon': geom={'type':'MultiPolygon','coordinates':[[ring(x) for x in p] for p in g['arcs']]}
        else: continue
        out.append({'properties':g.get('properties',{}),'geometry':geom})
    return out
