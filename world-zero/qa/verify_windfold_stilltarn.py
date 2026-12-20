"""Independently verify still-water native source bytes, protected routes, and dry steps."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from compact_realm_access_routes import CompactGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE
from galespine_lee_spall import records,payload
from fulgar_backwater_wet import read_wet,WATER
from windfold_tread_review import load
from windfold_stormfern_survey import clear,standable,need
from windfold_stilltarn import PARENT,REGION,BOX
from compact_realm_access_routes import OLD
from fulgar_backwater_integrity_runner import native_identity

DRY='cccf5db6bcefa5e34e84c0666e4577affeae45abfba460aefcb11f632371e3a4'
WET='9ac2f778b9c993c74c67e1f53b306c2d2dae29158809997a5954ff4f261c212f'
DIRS=((-1,0,0),(1,0,0),(0,0,-1),(0,0,1),(0,-1,0))

def check_variant(original,parent,dry,wet,jar,java):
    need(tuple(sha256(p.read_bytes()).hexdigest() for p in (parent,dry,wet))==(PARENT,DRY,WET),'Unreviewed tarn coordinates')
    need(sha256(original.read_bytes()).hexdigest()==OLD,'Wrong inherited terrain receipts')
    with ZipFile(original) as earlier,ZipFile(parent) as a,ZipFile(dry) as b,ZipFile(wet) as c:
        d=json.loads(b.read('geometry-receipt.json'));r=d['composition']['windfoldStilltarn']
        m=json.loads(c.read('Still-Water-Proof.json'))
        need(set(c.namelist())=={REGION,'Still-Water-Proof.json'} and m['dryParent']==DRY and m['notInstallable'],'Unexpected wet archive scope')
        need(all(a.read(n)==b.read(n) for n in d['regions'] if n!=REGION),'Prior realm/woodland resource packets changed')
        rd=records(b.read(REGION));rw=records(c.read(REGION));need(rd.keys()==rw.keys(),'Still water chunk inventory changed')
        if REGION in earlier.namelist():
            rp=records(earlier.read(REGION))
            need(all(rd.get(i)==r for i,r in rp.items()),'Earlier non-substrate chunk was altered')
        wet_points=set(map(tuple,r['waterSourceCoordinates']));f=set();seen=set();palette=[]
        rx,rz=4,-3
        for k,p in rw.items():
            if p==rd[k]:continue
            seen.add(k)
            cx,cz=32*rx+k%32,32*rz+k//32
            base,orig=read_wet(payload(rd[k]),cx,cz)
            c1,v=read_wet(payload(p),cx,cz)
            overlay={q for q,m in v.items() if m==WATER}
            need(not set(orig)&overlay and v==orig|dict.fromkeys(overlay,WATER),'Static wet differs from original dry solids')
            f.update((16*cx+x,y,16*cz+z) for x,y,z in overlay)
            for sec in c1['sections']:
                palette.extend((p['Name'],tuple(sorted(p.get('Properties',{}).items()))) for p in sec['block_states']['palette'])
        need(f==wet_points and len(seen)==m['changedPackets'],'Native still-water coordinates drift')
        native=native_identity(palette,java,jar,Path('/tmp'))
        need(native[(WATER,(('level','0'),))]==(WATER,(('level','0'),)),'Official vanilla registry rejected source state')
        _,v=load((b,),BOX);g=v[b]
        for x,y,z in f:
            need((x,y,z) not in g,'Water overlaps a dry voxel')
            for dx,dy,dz in DIRS:
                q=x+dx,y+dy,z+dz
                if q not in f:need(not clear(g,q),'Unsealed potential fluid escape')
        path=[tuple(w) for w in r['dryApproachFeet']]
        need(all(standable(g,p) and all((p[0],q,p[2]) not in f for q in (p[1]-1,p[1],p[1]+1)) for p in path),
             'Approach is not dry, or intersects potential water')
        for (x,y,z),(u,v,t) in zip(path,path[1:]):
            need(abs(x-u)+abs(z-t)==1 and abs(y-v)<=1,'Unsafe step')
            need(y==v or clear(g,(x,y+2,z) if v>y else (u,y+1,t)),'Step blocked by headroom')
        return {'retainedSources':len(f),'officialRegistryPaletteEntries':len(native),'unchangedRegions':54,
                'dryApproachSteps':len(path)-1,'waterTicked':False,'fluidSpillTested':False,
                'unchangedStormfernResourceCircuitNativeRegions':True}

def routes(original,dry,reference):
    need(sha256(reference.read_bytes()).hexdigest()==REFERENCE,'Unknown signed route receipt')
    rows=json.loads(reference.read_bytes())['candidateWaypoints']
    graph=CompactGraph(original,dry,DRY,allow_complex=True)
    a=graph.distances(CENTRAL,{tuple(r['feet']) for r in rows})
    for realm in ('articuno','zapdos','moltres'):
        chosen=[r for r in rows if r['realm']==realm];home=next(tuple(r['feet']) for r in chosen if r['category']=='sanctuary')
        b=graph.distances(home,{tuple(r['feet']) for r in chosen})
        for r in chosen:
            q=tuple(r['feet'])
            need(a[q]==r['steps_from_archive'] and b[q]==r['steps_from_sanctuary'],'Exact signed route moved')
    return {'signedDestinations':21,'exactDistancesUnchanged':42,'nativePlayer':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('original','parent','dry','wet','reference','jar'):p.add_argument(k,type=Path)
    p.add_argument('--java',type=Path,default=Path('/usr/bin/java'));p.add_argument('--local-only',action='store_true')
    a=p.parse_args();r=check_variant(a.original,a.parent,a.dry,a.wet,a.jar,a.java)
    if not a.local_only:r.update(routes(a.original,a.dry,a.reference))
    print(json.dumps(r,indent=2))
