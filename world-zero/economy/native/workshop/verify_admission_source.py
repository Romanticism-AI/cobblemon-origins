"""Bind the three reviewed native admission courts to exact existing Workshop commands."""
import argparse,json,re
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from hashlib import sha256

REVIEW='f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197'
WORKSHOP='b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630'
def h(v):return sha256(v).hexdigest()
def verify(path):
    raw=path.read_bytes()
    if h(raw)!=REVIEW:raise ValueError('wrong exact review')
    with ZipFile(BytesIO(raw)) as z:w=z.read('REVIEW_ONLY/ORIGINS-Canonical-Workshops-OFF.zip')
    if h(w)!=WORKSHOP:raise ValueError('wrong exact Workshop')
    source=Path(__file__).with_name('WorkshopAdmission.java').read_text()
    rows=re.findall(r'^ (?:ARTICUNO|ZAPDOS|MOLTRES)\(\d+,"([a-z]+)",(-?\d+),(-?\d+),(-?\d+),"([a-z_]+)",(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)\)',source,re.M)
    if len(rows)!=3:raise ValueError('native exact court metadata changed')
    result={}
    with ZipFile(BytesIO(w)) as z:
        p='data/origins_professions/function/'
        for realm,x,y,a,material,sx,sy,sz in rows:
            x,y,a=map(int,(x,y,a))
            expected={(i,j,k,material if j==y else 'air') for i in range(x-1,x+2) for j in range(y,y+3) for k in range(a-1,a+2)}
            court=z.read(p+'court/'+realm+'.mcfunction').decode()
            found={(int(i),int(j),int(k),m) for i,j,k,m in re.findall(r'^execute unless block (-?\d+) (-?\d+) (-?\d+) minecraft:([a-z_]+) run return 0$',court,re.M)}
            loads={(int(i),int(j),int(k)) for i,j,k in re.findall(r'^execute unless loaded (-?\d+) (-?\d+) (-?\d+) run return 0$',court,re.M)}
            if found!=expected or loads!={(i,y,k) for i in range(x-1,x+2) for k in range(a-1,a+2)}:raise ValueError('native court state or loaded guard differs: '+realm)
            dispatch=z.read(p+'player/'+realm+'.mcfunction').decode()
            observed=re.findall(r'^execute if entity @s\[x=([^,]+),y=([^,]+),z=([^,]+),distance=\.\.3\] if score @s owrp_input matches \d+ run function origins_professions:craft/(?!check/)([^/]+)/([123])$',dispatch,re.M)
            if len(observed)!=(3 if realm=='articuno' else 6) or not all((float(i),float(j),float(k))==(float(sx),float(sy),float(sz)) for i,j,k,_,_ in observed):raise ValueError('paid dispatch differs: '+realm)
            result[realm]={'states':len(found),'loaded':len(loads),'paid_dispatches':len(observed)}
    return dict(schema='origins/workshop-admission-court-source/1',workshop=WORKSHOP,realms=result,legacyWriterRequiresOff=True,hostInstalled=False)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('review',type=Path);print(json.dumps(verify(parser.parse_args().review),sort_keys=True))
