"""Two native authored Ashen Crown old-plateau dry cave environments, OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
BASE='652c834ebd0e8c80368631089c6e2dc2bad5501d9e941ece5b7f95784fa49aee'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
GUARDS='d48c70b2ae1f1e77ba83bdb2457aa14fbd7552fee0ce7b37119da23d117fc460'
SITES={
 'Ashen Fault Den':{'root':'F068','level':10,'center':(119,2217),'floor':153,'direction':(0,-1),'rows':((1,-1,0),(2,-1,1),(3,-1,1),(4,-1,1),(5,-2,1),(6,-2,1),(7,-2,2),(8,-2,2),(9,-3,2),(10,-3,3),(11,-3,3),(12,-3,3),(13,-4,3),(14,-4,3),(15,-3,2),(16,-2,1)),'bed':(13,0),'observer':(7,0)},
 'Ashen Basalt Rift':{'root':'F089','level':10,'center':(236,2112),'floor':157,'direction':(-1,0),'rows':((1,-2,1),(2,-2,2),(3,-2,2),(4,-3,2),(5,-3,3),(6,-3,3),(7,-4,3),(8,-4,4),(9,-4,4),(10,-5,4),(11,-5,5),(12,-5,5),(13,-6,5),(14,-6,6),(15,-6,6),(16,-6,6),(17,-5,6),(18,-5,5),(19,-4,4),(20,-3,3)),'bed':(16,0),'observer':(9,0)}
}
D4=((1,0),(-1,0),(0,1),(0,-1))
def plan(survey,guards):
    T=np.load(survey);H=T['height'];B=T['bottom'];X,Z=map(int,T['offset']);guard=set(map(tuple,json.loads(guards.read_bytes())['columns']));edits={};res={}
    for name,s in SITES.items():
        cx,cz=s['center'];Y=s['floor'];dx,dz=s['direction'];ax,az=-dz,dx
        def xyz(i,j):return cx+i*dx+j*ax,cz+i*dz+j*az
        f={xyz(i,j) for i,a,b in s['rows'] for j in range(a,b+1)};roof=0;openroof=0
        for i,a,b in s['rows']:
            for j in range(a,b+1):
                x,z=xyz(i,j);t=int(H[z-Z,x-X]);bot=int(B[z-Z,x-X]);need((x,z) not in guard and bot<=Y<=t,'Ashen protected or unsupported old source')
                if s['root']=='F068':ceil=Y+2 if i<5 else Y+3 if abs(j)>2 or i<10 else Y+4
                else:ceil=Y+4 if i<7 else Y+5 if abs(j)>3 or i<12 else Y+6
                for y in range(Y+1,min(t,ceil)+1):edits[x,y,z]=None
                if t>ceil:
                    roof+=1;edits[x,ceil+1,z]='minecraft:blackstone' if abs(j)<3 else 'minecraft:basalt'
                else:openroof+=1
                edits[x,Y,z]='minecraft:tuff' if s['root']=='F068' and abs(j)>1 else 'minecraft:basalt' if (x+z)%4 else 'minecraft:andesite'
                for ox,oz in D4:
                    xx,zz=x+ox,z+oz
                    if (xx,zz) in f:continue
                    need((xx,zz) not in guard,'Ashen cave side touches protected column')
                    tt=int(H[zz-Z,xx-X]);bb=int(B[zz-Z,xx-X])
                    for y in range(Y+1,min(tt,ceil+1)+1):
                        if bb<=y:edits[xx,y,zz]='minecraft:blackstone' if y>=Y+3 else 'minecraft:basalt'
        def feet(p):
            x,z=xyz(*p);return x,Y+1,z
        res[name]={**s,'footColumns':sorted(f),'actualRoofedColumns':roof,'actualOpenMouthColumns':openroof,'bedFeet':feet(s['bed']),'observerFeet':feet(s['observer']),'exitFeet':(cx,Y+1,cz),'runtimeActivated':False}
    need(all((x,z) not in guard for x,y,z in edits),'actual Ashen protected column overlap')
    return edits,res
def build(base,old,survey,guards,out,oldout):
    need(tuple(h(p.read_bytes()) for p in (base,old,guards,survey))==(BASE,OLD,GUARDS,'1d199cbc64afb6b265f806319bd057795dd1070a62e4a596bc9cc001ef665dda'),'wrong exact Ashen inputs');edits,sites=plan(survey,guards);by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
    proof={};count=Counter()
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst,ZipFile(oldout,'x') as oldDst:
        meta=json.loads(a.read('geometry-receipt.json'));om=json.loads(o.read('geometry-receipt.json'));rows=meta['regions'];oldrows=om['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            need(n in oldrows,'Ashen target region not old native');oldraw=o.read(n);p=records(orig);op=records(oldraw);pack=dict(p);oldpack=dict(op);rx,rz=map(int,n[9:-4].split('.'));local=Counter()
            for i,j in by[n].items():
                need(i in p and i in op,'Ashen source packet lacks original old terrain');cx,cz=rx*32+i%32,rz*32+i//32;opts=nursery_opts(cx,cz);newopts=dict(opts,macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True)
                before=parse_chunk(payload(p[i]),cx,cz,**newopts);oldBefore=parse_chunk(payload(op[i]),cx,cz,**opts);after=dict(before);oldAfter=dict(oldBefore)
                for k,m in j.items():
                    need(k in before and k in oldBefore and before[k]==oldBefore[k],'Ashen exact old/current raw source mismatch')
                    if before[k]==m:continue
                    if m is None:del after[k];del oldAfter[k];local['dryRemoved']+=1
                    else:after[k]=m;oldAfter[k]=m;local['dryMaterialChanged']+=1
                pack[i]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in newopts.items() if k!='extra_dry'}));oldpack[i]=encode(chunk_nbt(cx,cz,oldAfter,**{k:v for k,v in opts.items() if k!='extra_dry'}))
                u,v=raw_states(p[i]),raw_states(pack[i]);ou,ov=raw_states(op[i]),raw_states(oldpack[i]);delta={k for k in u.keys()|v.keys() if u.get(k)!=v.get(k)};need(delta=={k for k in ou.keys()|ov.keys() if ou.get(k)!=ov.get(k)}=={k for k in j if before.get(k)!=after.get(k)},'Ashen actual native change set mismatch');need(all(u[k]==ou[k] and v.get(k)==ov.get(k) for k in delta),'Ashen old/current actual state divergence')
            raw=rebuild(orig,pack);oldnew=rebuild(oldraw,oldpack);need(records(raw)==pack and records(oldnew)==oldpack,'Ashen region packet roundtrip')
            for row,r0 in ((rows[n],raw),(oldrows[n],oldnew)):row['sha256']=h(r0);row['dry_blocks']-=local['dryRemoved']
            zip_item(dst,n,raw);zip_item(oldDst,n,oldnew);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),'oldSourceRegion':h(oldraw),'oldTargetRegion':h(oldnew),**local};count.update(local)
        for n in sorted(oldrows):
            if n not in by:zip_item(oldDst,n,o.read(n))
        for m in (meta,om):m['dry_blocks']-=count['dryRemoved']
        rec={'schema':'origins/ashen-crown-deep-ecology/1','base':BASE,'oldBase':OLD,'sites':sites,'regions':proof,'changes':dict(count),'protectedColumnsTouched':0,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        meta['composition']['ashenCrownDeepEcology']=rec;om['composition']['ashenCrownDeepEcology']=rec
        for z,m in ((dst,meta),(oldDst,om)):zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF actual Ashen Crown two deep cave niches, no runtime.\n')
    return {'archive':h(out.read_bytes()),'oldGeometryProofArchive':h(oldout.read_bytes()),**rec}
if __name__=='__main__':
 p=ArgumentParser(description=__doc__)
 for k in ('base','old','survey','guards','out','oldout'):p.add_argument(k,type=Path)
 print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
