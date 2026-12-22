"""OFF actual shallow marsh backswale and decaying horizontal log in exact wet72+Rimewood."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
from zipfile import ZipFile
import json,sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','platform','continental','qa','moltres','wildlife','economy','zapdos')]
from offline_anvil import (chunk_nbt,parse_chunk,RUSHWATER_MARSH_SOURCES,RUSHWATER_MARSH_ROWS,
                            RUSHWATER_FALLEN_LOGS,RUSHWATER_LOG_X,RIMEWOOD_POOL_SOURCES,MELTWATER_SOURCES)
from galespine_lee_spall import records,payload,first_hit
from stormlee_rainweir import rebuild,encode,zip_item
from dove_gully_native_join import stance_graph,walk,reconstruct
from three_realm_starter_hunt_acreage import collision
BASE='e56e586c893360f3008653ddf42cd964f43aefd5d36e1dd6b3c5fc35c674388e'
REGION='region/r.1.1.mca'
WATER=RUSHWATER_MARSH_SOURCES
COLS=frozenset(p[::2] for p in WATER)
LOWER=frozenset(p[::2] for p in WATER if p[1]==66)
RIM=frozenset((x+dx,z+dz) for x,z in COLS for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)))-COLS
BOUNDS=(900,980,540,625)
# Deliberate marsh-edge clusters: thin clay on the saturated east/bottom
# bank, moss and individual fern clumps on the open western shelves,
# dark damp podzol associated with the existing basin's fallen spruce.
CLAY=((926,553),(927,553),(928,554),(929,554),(929,561),(928,562),(927,562),(926,563),(925,563))
MOSS=((917,555),(917,556),(918,554),(918,557),(919,553),(920,553),(916,555),(916,556),(915,556),
      (919,558),(920,558),(921,559),(921,560),(922,561),(922,562),(920,559),(920,560),(920,561),(921,561),(921,562),
      (930,555),(931,556),(932,557),(932,558),(931,559),(930,560),(933,556),(933,558),(934,558))
PODZOL=((914,553),(915,553),(916,553),(917,553),(913,553),(918,553),(914,552),(915,552),
        (916,552),(917,552),(914,554),(915,554),(916,554))
FERN=((917,555),(918,557),(919,553),(916,556),(920,558),(921,560),(922,562),
      (920,561),(930,555),(931,559),(933,556),(934,558),(913,553),(914,552),(918,553))
# Native snow/ice prior habitat and all earlier physical resource contracts
# remain outside the explicitly listed affected cells. New bank observer
# remains outside the protected 48-tread Spearow contact lane.
OLD_BED=(933,70,569);OLD_OBS=(925,70,571);OLD_HUNT=(919,69,614)
LOTAD=(925,66,557);SHROOMISH=(914,69,557);OBS=(933,69,557)
ROTATION_SITE='rushwater-flats'
D4=((1,0),(-1,0),(0,1),(0,-1))
OPTS=dict(persistent_spruce=True,wetland_plants=True,cook_plants=True,commercial_shelf=True,stormfern_hosts=True,extra_dry={'moss_block'})
MINERALS={'tuff','andesite','clay'}
def h(raw):return sha256(raw).hexdigest()
def need(v,msg):
    if not v:raise ValueError(msg)
def region(cx,cz):return f'region/r.{cx//32}.{cz//32}.mca'
def decode(p,cx,cz,wet=False):return parse_chunk(payload(p),cx,cz,**OPTS,rushwater_marsh_sources=wet)
def read(z,bounds,wet=False):
    xa,xb,za,zb=bounds;world={};cache={}
    for cz in range(za//16,zb//16+1):
        for cx in range(xa//16,xb//16+1):
            n=region(cx,cz)
            if n not in z.namelist():continue
            if n not in cache:cache[n]=records(z.read(n))
            p=cache[n].get(cx%32+32*(cz%32))
            if p is None:continue
            for (x,y,z0),m in decode(p,cx,cz,wet).items():
                X,Z=cx*16+x,cz*16+z0
                if xa<=X<=xb and za<=Z<=zb:world[X,y,Z]=m.removeprefix('minecraft:')
    return world
def design(old):
    need(len(COLS)==90 and len(LOWER)==25 and len(WATER)==115 and len(RIM)==34,'wrong exact marsh contour')
    need(not(WATER&(MELTWATER_SOURCES|RIMEWOOD_POOL_SOURCES)),'other source wet scope overlaps')
    need(Counter(old.get(p) for p in WATER)=={'tuff':90,'andesite':25},'unexpected excavated mineral state')
    need(all((x,67,z) in old for x,z in RIM),'uncontained marsh edge')
    need(all((x,65 if (x,z) in LOWER else 66,z) in old for x,z in COLS),'source water lacks bottom')
    need(not any((x,z) in COLS and y>67 for x,y,z in old),'existing vegetation/roof above marsh')
    # Top-material transition only where exact old dry surface is mineral,
    # no artificial broad rectangle, no overwrite of nodes or structures.
    top={}
    for (x,y,z),m in old.items():
        if m in ('fern','short_grass','brown_mushroom'):continue
        top[x,z]=max(top.get((x,z),-999),y)
    new=dict(old);diff={p:'water' for p in WATER}
    shore={}
    for material,points in (('clay',CLAY),('moss_block',MOSS),('podzol',PODZOL)):
        for x,z in points:
            p=x,top[x,z],z
            need((x,z) not in COLS and p not in diff and old.get(p) in MINERALS,'unexpected vegetation-bank material '+str(p))
            diff[p]=material;shore[x,z]=p
    for x,z in FERN:
        p=shore[x,z];target=(x,p[1]+1,z)
        need(diff[p] in ('moss_block','podzol') and target not in old and target not in diff,'fern not rooted in dry mineral-bank plant surface')
        diff[target]='fern'
    for p in RUSHWATER_FALLEN_LOGS:
        x,y,z=p;need((x,z) in PODZOL and shore[x,z]==(x,y-1,z) and p not in old and p not in diff,'fallen log support mismatch')
        diff[p]=RUSHWATER_LOG_X.removeprefix('minecraft:')
    new.update(diff)
    need(not ({(x,y,z) for x in range(928,940) for z in range(568,572) for y in range(69,73)}&diff.keys()),'protected Spearow contact lane overlap')
    # Every authored old plant/wood/shore cell is a native explicit state;
    # no "real" lootable foraging nodes registered by this review.
    return new,diff,{'waterConversions':115,'rimColumns':34,'oneLayerSurfaceColumns':90,'twoDeepColumns':25,
                    'materialOnlyShoreEdits':len(shore),'fernAdditions':len(FERN),'horizontalFallenLogBlocks':len(RUSHWATER_FALLEN_LOGS),
                    'oldOccupiedCellsRemoved':0}
def local_audit(old,new):
    def blocks(w):
        res=collision(w)
        # Existing native log and dirt are full cubes; the explicitly
        # encoded horizontal log is equivalent in collision to a stock
        # full cube, not a new dry-air node.
        return {p:('tuff' if m in ('dirt','spruce_log','spruce_log[axis=x]') else m) for p,m in res.items()}
    a,b=blocks(old),blocks(new);g0,g1=stance_graph(a),stance_graph(b)
    _,d0=walk(a,g0,OLD_HUNT);_,d1=walk(b,g1,OLD_HUNT)
    need((d0[OLD_BED],d0[OLD_OBS])==(d1[OLD_BED],d1[OLD_OBS]),'old Rushwater hunt distance changed')
    x,y,z=LOTAD
    need(all(new.get((X,Y,Z))=='water' for X in range(x-2,x+3) for Z in range(z-2,z+3) for Y in (66,67)),'Lotad submerged body margin differs')
    x,y,z=SHROOMISH
    need(all(new.get((X,y-1,Z)) in ('tuff','andesite','moss_block','podzol') and all((X,Y,Z) not in new for Y in range(y,y+3))
             for X in range(x-1,x+2) for Z in range(z-1,z+2)),'Shroomish dry floor/headroom differs')
    need(OBS in d1 and SHROOMISH in d1,'new marsh dry refuge unreachable')
    # Show the wet habitat from actual existing player footing; water
    # is excluded only from solid sightline obstruction, never dry support.
    eye=(OBS[0]+.5,OBS[1]+1.62,OBS[2]+.5);target=(LOTAD[0]+.5,67.9,LOTAD[2]+.5)
    need(first_hit({p:m for p,m in new.items() if m!='water'},eye,target) is None,'native marsh source surface hidden')
    # Distinct dry paths away from the pool and old protected hunt lane.
    excludes={(x,y,z) for x in range(928,940) for z in range(568,572) for y in range(68,74)}
    p,d=walk(b,g1,OBS,exclude=excludes)
    n=sorted((v for v,q in d.items() if 8<=q<=24 and v[2]<=OBS[2]-5),key=lambda v:(d[v],v))
    need(bool(n),'no north dry retreat');ra=reconstruct(p,n[0])
    p,d=walk(b,g1,OBS,exclude=excludes|set(ra[1:]))
    s=sorted((v for v,q in d.items() if 8<=q<=24 and v[2]>=OBS[2]+5),key=lambda v:(d[v],v))
    need(bool(s),'no south dry retreat');rb=reconstruct(p,s[0]);need(not(set(ra[1:])&set(rb[1:])),'one bank retreat aliases second')
    # Actual dry model stance near decaying horizontal spruce, with
    # closest four-log support rooted in original contiguous marsh.
    return {'oldHuntBedAndObserverDistances':[d1[OLD_BED],d1[OLD_OBS]],'lotadTwoDeepModelCenter':LOTAD,
            'shroomishDryModelBed':SHROOMISH,'observer':OBS,'observerSurfaceRayClear':True,
            'oldHuntToObserver':d1[OBS],'oldHuntToDryBed':d1[SHROOMISH],'dryRetreats':[ra,rb]}
def build(parent,out,codec):
    need(h(parent.read_bytes())==BASE,'exact previous wet72+Rimewood map required')
    with ZipFile(parent) as z:
        meta=json.loads(z.read('geometry-receipt.json'));rows=meta['regions'];need(len(rows)==55 and set(z.namelist())==set(rows)|{'README.txt','geometry-receipt.json'},'wrong base map')
        old=read(z,BOUNDS);new,diff,proof=design(old);proof.update(local_audit(old,new))
        raw=z.read(REGION);need(h(raw)==rows[REGION]['sha256'] and not rows[REGION].get('source_water',0),'wrong exact backswale source region')
        packets=records(raw);revised=dict(packets);by=defaultdict(dict);witness=[]
        for (x,y,z0),m in diff.items():
            need(region(x//16,z0//16)==REGION,'new habitat leaves intended region')
            by[x//16,z0//16][x%16,y,z0%16]='minecraft:'+m
        final_dry=0
        for (cx,cz),delta in sorted(by.items()):
            idx=cx%32+32*(cz%32);p=packets[idx];before=decode(p,cx,cz)
            matched=False
            for sp,wp,cp in product((False,True),repeat=3):
                try:
                    if payload(p)==chunk_nbt(cx,cz,before,persistent_spruce=sp,wetland_plants=wp,cook_plants=cp,commercial_shelf=True,stormfern_hosts=True):
                        matched=True;break
                except ValueError:continue
            need(matched,'old exact touched packet metadata cannot be reproduced')
            after=before|delta
            data=chunk_nbt(cx,cz,after,persistent_spruce=True,wetland_plants=True,cook_plants=True,
                           commercial_shelf=True,stormfern_hosts=True,rushwater_marsh_sources=True)
            packed=encode(data);need(decode(packed,cx,cz,True)==after,'new native cell state differs')
            need(all(after.get(q)==m for q,m in before.items() if q not in delta),'unrelated old native cell changed')
            revised[idx]=packed;nwater=sum(v=='minecraft:water' for v in after.values());final_dry+=len(after)-nwater
            witness.append({'chunk':[cx,cz],'packet':idx,'oldNbt':h(payload(p)),'newNbt':h(data),
                            'oldExact':len(set(before)-set(delta)),'newCells':len(set(delta)-set(before)),'waterSources':nwater})
        native=rebuild(raw,revised);need(records(native)==revised and revised.keys()==packets.keys(),'packet roster differs')
        need(meta['source_water']==113,'prior independent water scopes changed')
        dry_delta=len(FERN)+len(RUSHWATER_FALLEN_LOGS)-len(WATER)
        rows[REGION].update(sha256=h(native),dry_blocks=rows[REGION]['dry_blocks']+dry_delta,source_water=115)
        meta['dry_blocks']+=dry_delta;meta['source_water']+=115
        proof.update({'schema':'origins/rushwater-marsh-backswale-review/1','base':BASE,'region':REGION,
                      'oldRegion':h(raw),'newRegion':h(native),'changedPackets':witness,'otherRegionsExact':54,
                      'waterSources':sorted(WATER),'fallenLogStates':sorted(RUSHWATER_FALLEN_LOGS),'totalSourceWater':228,
                      'changedNativeCells':len(diff),'sourceRoots':['F045','F057'],'primaryExclusiveSlot':ROTATION_SITE,
                      'newSimultaneousSlots':0,'stage33AuthorityRepinned':False,'runtimeActivated':False,'visualApproval':False})
        meta['composition']['rushwaterMarshBackswale']=proof
        with ZipFile(out,'x') as dest:
            for n,row in sorted(rows.items()):
                value=native if n==REGION else z.read(n);need(h(value)==row['sha256'],'region integrity differs');zip_item(dest,n,value)
            zip_item(dest,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(dest,'README.txt',b'OFF native marsh backswale, no fishing, capture, spawning or authority.\n')
        selected={r['packet']:revised[r['packet']] for r in witness};fixture=rebuild(raw,selected)
        desc=dict(chunks=len(selected),dry_blocks=final_dry,source_water=115,sha256=h(fixture))
        rec=dict(schema=meta['schema'],terrain_chunks=len(selected),dry_blocks=final_dry,source_water=115,regions={REGION:desc})
        with ZipFile(codec,'x') as dest:
            zip_item(dest,REGION,fixture);zip_item(dest,'geometry-receipt.json',json.dumps(rec,sort_keys=True).encode()+b'\n')
            zip_item(dest,'README.txt',b'OFF actual marsh native changed-packet fixture.\n')
    return {'archive':h(out.read_bytes()),'codec':h(codec.read_bytes()),'nativeChunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','out','codec'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
