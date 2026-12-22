"""V4 local approach refinement on exact V3. Natural smaller strata and no fern pillars."""
from argparse import ArgumentParser
from collections import defaultdict,deque
from math import sin,cos
from pathlib import Path
from zipfile import ZipFile
import json,sys
H=Path(__file__).resolve().parent;sys.path[:0]=[str(H.parent/p) for p in ('','qa','platform','wildlife/renewable_population','moltres','zapdos','articuno')]+[str(H)]
from mid_corridor_graded_entrances import (OLD,local,SITES,DIR,opts,region,h,need,D4,D8,FLORA,chunk_nbt,encode,rebuild,zip_item,records,payload,parse_chunk,raw_states)
BASE='2dd379e9e8efa26bdab0bfa9ea1983d0e6e2df56b9a6fa55c7631cee8078b9eb'
TREES={'minecraft:spruce_log','minecraft:spruce_leaves'}
def design(r,old,w):
    x0,y0,z0=SITES[r]['eye'];way=DIR[r];H={p:max(y for y,m in col.items() if m not in FLORA) for p,col in w.items()};levels={};delta={};plantmoves=[];cuts=[];caps=[]
    def allowed(p):
        x,z=p;d=(x-x0)*way;l=abs(z-z0)
        return p in H and p not in old and 1<=d<=47 and l<=25 and not any((x+dx,z+dz) in old for dx,dz in D8) and not any(m in TREES for m in w[p].values())
    # Remove the unnatural tall stone columns V3 left beneath existing
    # candidate ferns; retain/reseat the exact flora material on its
    # newly lowered moist bank. No protected slots or old flora affected.
    if r=='zapdos':
        for p,col in w.items():
            if not allowed(p) or not any(m in FLORA for m in col.values()):continue
            x,z=p;near=[H[q] for dx,dz in D4 if (q:=(x+dx,z+dz)) in H]
            if near and H[p]>min(near)+2:levels[p]=min(near)+1
    # Articuno's geometric stair front becomes varying melt-scour lips.
    # A small local height phase difference changes contour silhouette,
    # not a straight across-the-valley cut.
    if r=='articuno':
        for p,y in H.items():
            if not allowed(p):continue
            x,z=p;d=x-x0;l=abs(z-z0)
            if d>31 or l>11:continue
            low=[H[q] for dx,dz in D4 if (q:=(x+dx,z+dz)) in H and H[q]<y]
            if low and min(low)==y-1 and sin(z/3.6+d/6)+.7*cos(z/7-d/4)>.55:levels[p]=y-1
    # Feather into existing hills; no tall exposed sidewall created by
    # clipping a single moss/fern pillar or a snow drift lip.
    q=deque(sorted(levels));queued=set(q)
    while q:
        p=q.popleft();queued.discard(p);y=levels[p];x,z=p
        for dx,dz in D4:
            n=x+dx,z+dz
            if not allowed(n):continue
            if levels.get(n,H[n])>y+1:
                levels[n]=y+1
                if n not in queued:q.append(n);queued.add(n)
    for p,y in sorted(H.items()):
        if not allowed(p):continue
        x,z=p;d=(x-x0)*way;l=abs(z-z0);new=levels.get(p,y);col=w[p]
        if new<min(col)+3:raise ValueError('cut risks unsupported solid floor')
        if p in levels:
            plant=next(((a,m) for a,m in col.items() if m in FLORA),None)
            for a,m in col.items():
                if a>new:delta[x,a,z]=None
            if plant:
                delta[x,new+1,z]=plant[1];plantmoves.append([x,plant[0],z,new+1,plant[1]])
            cuts.append([x,y,z,new])
        if d>43 or l>19:continue
        # Distinct small overlapping natural deposits. The dry route
        # stays clear while locally revealing Articuno calcite/snow,
        # Zapdos green banks/clay and Moltres basalt clinker fragments.
        field=sin(x/4.8+z/8)+.67*cos(z/4.5-x/11)+.29*sin(x/2.2-z/3.3)
        verge=l-(4+1.8*sin(d/5))
        if r=='articuno':
            if verge>0 and field>-.3:cap='snow_block' if field>.48 else 'calcite'
            elif field>.54:cap='calcite'
            elif field<-.66:cap='andesite'
            else:cap='tuff'
        elif r=='zapdos':
            if any(m in FLORA for m in col.values()):cap='moss_block'
            elif verge>0:cap='moss_block' if field>-.45 else 'clay' if field<-.9 else 'tuff'
            elif field<-.32:cap='clay'
            else:cap='tuff' if field>.42 else 'andesite'
        else:
            if field>.49:cap='blackstone'
            elif field<-.62:cap='basalt'
            elif verge>0:cap='terracotta' if field<.05 else 'smooth_basalt'
            else:cap='tuff' if field>0 else 'smooth_basalt'
        cap='minecraft:'+cap
        if col[new]!=cap:delta[x,new,z]=cap;caps.append([x,new,z,cap])
    need(caps and (r=='moltres' or cuts),'no substantive natural approach variation')
    return delta,{'newFloorCuts':cuts,'relocatedNativeHerbs':plantmoves,'topMaterialChanges':caps,'editedNativeColumns':len({p[::2] for p in delta}),'originalColumnsEdited':0}

def build(old,base,out):
    need((h(old.read_bytes()),h(base.read_bytes()))==(OLD,BASE),'wrong exact source')
    with ZipFile(old) as a,ZipFile(base) as b:
        meta=json.loads(b.read('geometry-receipt.json'));rows=meta['regions'];by=defaultdict(lambda:defaultdict(dict));review={}
        for r,c in SITES.items():
            x,_,z=c['eye'];box=(x-56,x+56,z-34,z+34);delta,rec=design(r,local(a,box),local(b,box));review[r]=rec
            for (X,Y,Z),m in delta.items():
                cx,cz=X//16,Z//16;by[region(cx,cz)][cx%32+32*(cz%32)][X%16,Y,Z%16]=m
        revised={};total=0;proof={}
        for n,chunks in sorted(by.items()):
            raw=b.read(n);prior=records(raw);oldpack=records(a.read(n));later=dict(prior);rx,rz=map(int,n[9:-4].split('.'));count=0;witness=0
            for idx,delta in sorted(chunks.items()):
                cx,cz=rx*32+idx%32,rz*32+idx//32;options=opts(cx,cz);p=prior[idx];before=parse_chunk(payload(p),cx,cz,**options);after=dict(before)
                immutable=raw_states(oldpack[idx]) if idx in oldpack else {};need(not({q[::2] for q in immutable}&{q[::2] for q in delta}),'V4 overlaps old native column')
                for q,m in delta.items():
                    need(q in after,'missing exact V3 slot')
                    if m is None:del after[q]
                    else:after[q]=m
                count+=len(before)-len(after)
                chosen=dict(options);chosen.pop('extra_dry');data=chunk_nbt(cx,cz,after,**chosen);later[idx]=encode(data)
                need(parse_chunk(data,cx,cz,**options)==after,'native V4 readback mismatch');ra=raw_states(p);rb=raw_states(later[idx]);need(all(rb.get(q)==v for q,v in ra.items() if q not in delta),'unrelated native V3 state changed');need(all(rb.get(q)==v for q,v in immutable.items()),'old raw state changed');witness+=len(immutable)
            updated=rebuild(raw,later);need(records(updated)==later,'V4 packet table mismatch');rows[n].update(sha256=h(updated),dry_blocks=rows[n]['dry_blocks']-count);total+=count;revised[n]=updated
            proof[n]={'changedPackets':sorted(chunks),'netRemovedCells':count,'oldRawStatesExact':witness,'oldRegionSha256':h(raw),'newRegionSha256':h(updated)}
        meta['dry_blocks']-=total;rec={'schema':'origins/mid-corridor-entrance-materials/4','base':BASE,'originalSource':OLD,'realms':review,'regions':proof,'netRemovedNewDryCells':total,'oldOriginalCellsEdited':0,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False};meta['composition']['midCorridorEntranceMaterials']=rec
        with ZipFile(out,'x') as dest:
            for n,row in sorted(rows.items()):
                v=revised.get(n)
                if v is None:v=b.read(n)
                need(h(v)==row['sha256'],'native V4 region digest differs');zip_item(dest,n,v)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF natural approach refinement, no runtime.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','base','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
