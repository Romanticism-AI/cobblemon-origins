"""Independent native exposed resource host readback: OFF physical markers only."""
from pathlib import Path
from argparse import ArgumentParser
from zipfile import ZipFile
from fractions import Fraction
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import records,raw_states,h,need
from macro_late_resource_workfaces import BASE,OLD
from verify_macro_late_landmarks import local,native_dry_graph,distances,ray
FULL='2aca6eb40abc98bb9ddaed5fa79a6748c18ec92f43ea9b4eb9db1eab437cd876'
def verify(base,candidate,old):
    need(tuple(h(p.read_bytes()) for p in (base,candidate,old))==(BASE,FULL,OLD),'wrong exact late resource inputs')
    with ZipFile(base) as a,ZipFile(candidate) as b,ZipFile(old) as o:
        p,q=[json.loads(z.read('geometry-receipt.json')) for z in (a,b)];rec=q['composition']['macroLateResourceProspects'];carry=dict(q['composition']);carry.pop('macroLateResourceProspects');need(carry==p['composition'],'earlier native composition altered');expected={tuple(v['host']):v for v in rec['hosts']};changed={n for n in p['regions'] if a.read(n)!=b.read(n)};need(changed==set(rec['regions']),'resource region change mismatch');seen=set();other=0
        for n in changed:
            u,v=records(a.read(n)),records(b.read(n));op=records(o.read(n)) if n in o.namelist() else {};diff={i for i in u if u[i]!=v[i]};need(u.keys()==v.keys() and diff==set(rec['regions'][n]['packets']) and not diff&op.keys(),'unexpected prior mixed native packet change');rx,rz=map(int,n[9:-4].split('.'))
            for i in diff:
                cx,cz=rx*32+i%32,rz*32+i//32;aa,bb=raw_states(u[i]),raw_states(v[i]);need(aa.keys()==bb.keys(),'resource occupancy changed')
                for k in aa:
                    if aa[k]==bb[k]:other+=1;continue
                    x,y,z=k;p0=cx*16+x,y,cz*16+z;v0=expected[p0];need(aa[k]=={'Name':v0['actualSourceBefore']} and bb[k]=={'Name':v0['availablePhysicalMaterial']},'exact source/depleted native material differs');seen.add(p0)
        need(seen==expected.keys() and len(seen)==12,'actual resource native census')
        work=[]
        for s in q['composition']['macroLateLandmarks']['sites']:
            site=q['composition']['macroLateLandmarks']['sites'][s];cx,cz=site['center'];cells=local(b,cx,cz);oldc=local(a,cx,cz);g=native_dry_graph(cells);prior=native_dry_graph(oldc);need(g==prior,'resource topology changed');bed=tuple(site['stances']['bed']);d=distances(g,bed)
            for v in rec['hosts']:
                if v['site']!=s:continue
                host=tuple(v['host']);feet=tuple(v['workFeet']);dx,_,dz=v['faceNormal'];x,y,z=host;X,Y,Z=feet;need(feet in d and d[feet]==v['actualSiteBedToWorkDrySteps'],'resource work route differs');need((x+dx,y,z+dz) not in cells,'actual resource face occupied');start=(Fraction(X*2+1,2),Fraction(Y)+Fraction(162,100),Fraction(Z*2+1,2));end=(Fraction(x*2+1+dx,2),Fraction(y*2+1,2),Fraction(z*2+1+dz,2));need(not ray(cells,start,end),'actual resource face ray obstructed');work.append({'site':s,'host':host,'workFeet':feet,'actualLocalDrySteps':d[feet],'actualFaceRayClear':True,'actualPhysicalAvailableMaterial':cells[host],'prospectiveDepletedBase':oldc[host]})
    return {'archive':FULL,'actualNativePhysicalHosts':len(seen),'otherRawStatesExact':other,'priorOccupancyAndAllRouteDistancesEquivalent':True,'workProof':work,'runtimeActivated':False,'paidMaterialAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','candidate','old'):p.add_argument(k,type=Path)
    print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
