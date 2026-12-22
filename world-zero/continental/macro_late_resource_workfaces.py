"""Actual exposed late resource prospect hosts. No harvest, stock or economy authority."""
from pathlib import Path
from argparse import ArgumentParser
from collections import defaultdict,Counter
from zipfile import ZipFile
from fractions import Fraction
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_macro_late_landmarks import local,native_dry_graph,distances,ray,D4
BASE='04fc79178b43d8bd1c9594a9ff4e90af369bcfef5d1e5eb71b1f771ba345f56b'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
PROSPECTS={
 'Whisperice Teeth':('Whisperice Frostiron Prospect','minecraft:iron_ore',9,'Frostiron material look only; no commercial issuer transfer'),
 'Thunderfault Stones':('Thunderfault Copper Prospect','minecraft:copper_ore',9,'Copper source appearance only; no Blackglass or stock identity transfer'),
 'Kilnward Ash Bowl':('Kilnward Calcite Seam','minecraft:calcite',8,'Calcite physical sample; no Redwash provider authority'),
 'Kilnward Embercrust Lee':('Embercrust Cinderiron Prospect','minecraft:iron_ore',7,'Iron ore physical sample; no new material or recipe registration')}
def select(arc,sites):
    hosts=[];edits={}
    for name,s in sites.items():
        label,m,level,note=PROSPECTS[name];cx,cz=s['center'];cells=local(arc,cx,cz);g=native_dry_graph(cells);bed=tuple(s['stances']['bed']);d=distances(g,bed);rocks=set(map(tuple,s['rockColumns']));options=[]
        for x,z in sorted(rocks):
            for dx,dz in D4:
                xx,zz=x+dx,z+dz
                if (xx,zz) in rocks:continue
                for feet in g:
                    if feet[0]!=xx or feet[2]!=zz or feet not in d or not 4<=d[feet]<=20:continue
                    Y=feet[1]
                    for y in (Y,Y+1):
                        host=(x,y,z);source=cells.get(host)
                        if source not in ('minecraft:calcite','minecraft:packed_ice','minecraft:basalt','minecraft:stone','minecraft:andesite','minecraft:blackstone','minecraft:tuff','minecraft:smooth_basalt') or source==m:continue
                        start=(Fraction(xx*2+1,2),Fraction(Y)+Fraction(162,100),Fraction(zz*2+1,2));end=(Fraction(x*2+1+dx,2),Fraction(y*2+1,2),Fraction(z*2+1+dz,2));hit=ray(cells,start,end)
                        if hit:continue
                        # Avoid insertion envelope or obstructed source face.
                        if abs(x-bed[0])<=2 and abs(z-bed[2])<=2:continue
                        options.append((abs(d[feet]-10),host,feet,(dx,0,dz),source,d[feet]))
        chosen=[]
        for _,host,feet,normal,source,steps in sorted(options):
            if any(abs(host[0]-p[0])+abs(host[2]-p[2])<4 for p in chosen):continue
            chosen.append(host);edits[host]=m;hosts.append({'site':name,'prospect':label,'realm':s['realm'],'proposedLevel':level,'host':host,'actualSourceBefore':source,'availablePhysicalMaterial':m,'prospectiveDepletedBase':source,'workFeet':feet,'faceNormal':normal,'actualSiteBedToWorkDrySteps':steps,'note':note,'runtimeActivated':False,'paidMaterialAuthority':False})
            if len(chosen)==3:break
        need(len(chosen)==3,'not enough exposed distinct actual hosts '+name)
    return edits,hosts
def build(base,old,out):
    need(tuple(h(p.read_bytes()) for p in (base,old))==(BASE,OLD),'wrong exact resource source');by=defaultdict(lambda:defaultdict(dict))
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];edits,hosts=select(a,meta['composition']['macroLateLandmarks']['sites'])
        for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
        proof={}
        for n in sorted(rows):
            raw=a.read(n)
            if n not in by:zip_item(dst,n,raw);continue
            p=records(raw);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(p);rx,rz=map(int,n[9:-4].split('.'))
            for i,j in by[n].items():
                need(i in p and i not in op,'resource source touches earlier mixed packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'macro_woodland':True,'macro_habitat_sources':True,'moltres_cool_sources':True,'commercial_shelf':True};before=parse_chunk(payload(p[i]),cx,cz,extra_dry=frozenset({'moss_block'}),**opts);need(j.keys()<=before.keys(),'resource host not actual solid');after=before|j;pack[i]=encode(chunk_nbt(cx,cz,after,**opts));u,v=raw_states(p[i]),raw_states(pack[i]);need(u.keys()==v.keys() and {k for k in u if u[k]!=v[k]}==set(j),'resource source changes native occupancy or unrelated block')
            native=rebuild(raw,pack);need(records(native)==pack,'native resource host packet roundtrip');rows[n]['sha256']=h(native);zip_item(dst,n,native);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(raw),'targetRegion':h(native)}
        rec={'schema':'origins/macro-late-resource-prospects/1','base':BASE,'hosts':hosts,'regions':proof,'newPhysicalHosts':len(hosts),'nativeOccupancyChanges':0,'runtimeActivated':False,'paidMaterialAuthority':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroLateResourceProspects']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF exposed resource prospects; no paid stock, extraction or runtime authority.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','old','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
