"""V3: remove obstructive high new-cutbank teeth, broaden low graded approaches.
Exact broad V2 predecessor and pre-broad old source; no original voxel rewrite.
"""
from argparse import ArgumentParser
from collections import defaultdict,deque
from pathlib import Path
from zipfile import ZipFile
import json,sys
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE.parent/p) for p in ('','qa','platform','wildlife/renewable_population','moltres','zapdos','articuno')]+[str(HERE)]
from mid_corridor_landform_infill import BASE as OLD, SITES,opts,region,h,need,D4,D8,material,chunk_nbt,encode,rebuild,zip_item,FLORA
from galespine_lee_spall import records,payload
from offline_anvil import parse_chunk
from verify_leegrass_final_meadow import raw_states
BASE='76582ba2b946f2ea1f1703202e3daa57b1d1d71f556873cd2c3757f789c788ab'
DIR={'articuno':1,'zapdos':-1,'moltres':-1}
def local(z,box):
    xa,xb,za,zb=box;world={};cache={}
    for cz in range(za//16,zb//16+1):
        for cx in range(xa//16,xb//16+1):
            n=region(cx,cz)
            if n not in z.namelist():continue
            if n not in cache:cache[n]=records(z.read(n))
            p=cache[n].get(cx%32+32*(cz%32))
            if p is None:continue
            for (x,y,z0),m in parse_chunk(payload(p),cx,cz,**opts(cx,cz)).items():
                X,Z=cx*16+x,cz*16+z0
                if xa<=X<=xb and za<=Z<=zb:world.setdefault((X,Z),{})[y]=m
    return world

def design(realm,old,native):
    cfg=SITES[realm];X,Y,Z=cfg['eye'];direction=DIR[realm];pinned=set(cfg['gate']);before={p:max(v) for p,v in native.items()};orig={p:max(v) for p,v in old.items()}
    # Thin high new barrier teeth interrupt the native gate every other
    # column. Lower specifically the ones adjacent to independently
    # signed old gate vertices/fringe, never open a new distant crossing.
    levels={};teeth=[];slope=[]
    for p,t in before.items():
        x,z=p
        if p in orig:continue
        near=[(x+dx,z+dz) for dx,dz in D8 if (x+dx,z+dz) in orig]
        if not near:continue
        cardinal=[(x+dx,z+dz) for dx,dz in D4 if (x+dx,z+dz) in orig]
        if not any(any(abs(q[0]-v[0])+abs(q[1]-v[2])<=2 and abs(orig[q]+1-v[1])<=1 for v in pinned) for q in near):continue
        if not all(any(abs(q[0]-v[0])+abs(q[1]-v[2])<=2 and abs(orig[q]+1-v[1])<=1 for v in pinned) for q in cardinal):continue
        new=[before[q] for dx,dz in D8 if (q:=(x+dx,z+dz)) in before and q not in orig and before[q]<t-4]
        if not new or t<=max(orig[q] for q in near)+4:continue
        cap=max(max(orig[q] for q in near),min(new));need(t-cap>=4,'non-obstructive crest selected')
        levels[p]=cap;teeth.append((x,t,z,cap))
    # Broad low sightline, 28-block gentle walk-in with converging banks.
    # Only new columns sufficiently removed from old seam, keeping all
    # non-gate route exclusions intact. Grade blends toward original
    # hill by a variable-width shoulder; no vertical end cut.
    for p,t in before.items():
        x,z=p;d=(x-X)*direction;lateral=abs(z-Z)
        if p in orig or p in levels or not (1<=d<=39 and lateral<=15):continue
        if any((x+dx,z+dz) in orig for dx,dz in D8):continue
        if any(v in FLORA or v in {'minecraft:spruce_log','minecraft:spruce_leaves'} for v in native[p].values()):continue
        # A smooth trough rises 1 block per 4 blocks near the gate;
        # side shoulder and far taper blend into actual original grade.
        center=Y-1+max(0,d-3)//4
        if realm=='moltres':center=Y-1-max(0,d-3)//8
        cap=center+max(0,lateral-5)//2+max(0,d-25)
        if t>cap:levels[p]=cap;slope.append((x,t,z,cap))
    # Avoid steep grades on the newly opened trough: no arbitrary
    # height increase, propagate only from the newly carved floor.
    seeds=set(levels);queue=deque(sorted(levels));queued=set(levels)
    while queue:
        p=queue.popleft();queued.discard(p);value=levels[p];x,z=p
        for dx,dz in D4:
            q=x+dx,z+dz
            if q not in before or q in orig:continue
            # Keep non-gate seam crests closed; teeth are the only
            # allowed seam edits. Interior shoulders feather naturally.
            if q not in seeds and any((q[0]+u,q[1]+v) in orig for u,v in D8):continue
            if any(v in FLORA or v in {'minecraft:spruce_log','minecraft:spruce_leaves'} for v in native[q].values()):continue
            if levels.get(q,before[q])>value+1:
                levels[q]=value+1
                if q not in queued:queue.append(q);queued.add(q)
    feathered=[(x,before[x,z],z,y) for (x,z),y in levels.items() if (x,z) not in seeds]
    for p,new in list(levels.items()):
        need(new>=min(native[p])+3 and all(y in native[p] for y in range(new,before[p]+1)),'cut would expose unsupported column')
    delta={};states={}
    for (x,z),Y1 in sorted(levels.items()):
        c=native[x,z];oldTop=before[x,z];cap='minecraft:'+material(realm,x,z,Y1,Y1,False)
        need(all(c[y] not in {'minecraft:spruce_leaves','minecraft:spruce_log','minecraft:water'}|FLORA for y in range(Y1,oldTop+1)),'would cut a feature/water')
        for y in range(Y1+1,oldTop+1):delta[x,y,z]=None
        if c[Y1]!=cap:delta[x,Y1,z]=cap
        states[x,z]=(oldTop,Y1)
    need(teeth and slope,'graded entrance needs physical bank cut and approach '+realm)
    return delta,{'oldStandingEye':cfg['eye'],'highSeamTeeth':sorted(teeth),'gradedApproachColumns':sorted(slope),'featheredShoulderColumns':sorted(feathered),'allEditedColumns':len(states),'noOriginalOccupiedColumnsEdited':True}

def build(old,parent,out):
    need((h(old.read_bytes()),h(parent.read_bytes()))==(OLD,BASE),'wrong original or V2 geometry')
    with ZipFile(old) as a,ZipFile(parent) as b:
        meta=json.loads(b.read('geometry-receipt.json'));rows=meta['regions'];by=defaultdict(lambda:defaultdict(dict));review={}
        for r,c in SITES.items():
            x,_,z=c['eye'];bb=(x-62,x+62,z-48,z+48);previous=local(a,bb);current=local(b,bb)
            delta,rec=design(r,previous,current);review[r]=rec
            for (X,Y,Z),m in delta.items():
                cx,cz=X//16,Z//16;by[region(cx,cz)][cx%32+32*(cz%32)][X%16,Y,Z%16]=m
        revised={};total=0;proof={}
        for n,chunks in sorted(by.items()):
            raw=b.read(n);prior=records(raw);oldpack=records(a.read(n));later=dict(prior);rx,rz=map(int,n[9:-4].split('.'));count=0;witness=0
            for idx,delta in sorted(chunks.items()):
                cx,cz=rx*32+idx%32,rz*32+idx//32;options=opts(cx,cz);p=prior[idx];before=parse_chunk(payload(p),cx,cz,**options);after=dict(before)
                immutable=raw_states(oldpack[idx]) if idx in oldpack else {};need(not({q[::2] for q in immutable}&{q[::2] for q in delta}),'V3 overlaps an old native column')
                for q,m in delta.items():
                    need(q in after,'missing exact V2 cell')
                    if m is None:del after[q];count+=1
                    else:after[q]=m
                chosen=dict(options);chosen.pop('extra_dry');data=chunk_nbt(cx,cz,after,**chosen);later[idx]=encode(data)
                need(parse_chunk(data,cx,cz,**options)==after,'native V3 readback differs');ra=raw_states(p);rb=raw_states(later[idx]);need(all(rb.get(q)==v for q,v in ra.items() if q not in delta),'unrelated native V2 state changed');need(all(rb.get(q)==v for q,v in immutable.items()),'old raw state changed')
                witness+=len(immutable)
            updated=rebuild(raw,later);need(records(updated)==later,'V3 packet header differs');rows[n].update(sha256=h(updated),dry_blocks=rows[n]['dry_blocks']-count);total+=count;revised[n]=updated
            proof[n]={'changedPackets':sorted(chunks),'removedCells':count,'oldRawStatesExact':witness,'oldRegionSha256':h(raw),'newRegionSha256':h(updated)}
        meta['dry_blocks']-=total;rec={'schema':'origins/mid-corridor-graded-entrances/3','base':BASE,'originalSource':OLD,'realms':review,'regions':proof,'removedNewDryCells':total,'oldOriginalCellsEdited':0,'visualApproval':False,'runtimeActivated':False,'stage33AuthorityRepinned':False}
        meta['composition']['midCorridorGradedEntrances']=rec
        with ZipFile(out,'x') as dest:
            for n,row in sorted(rows.items()):
                v=revised.get(n)
                if v is None:v=b.read(n)
                need(h(v)==row['sha256'],'native region digest differs');zip_item(dest,n,v)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF actual graded broad corridor entries, no runtime.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','parent','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
