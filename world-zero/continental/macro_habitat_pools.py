"""Actual three irregular macro shore habitats, bounded static source water OFF."""
from pathlib import Path
from argparse import ArgumentParser
from collections import Counter,defaultdict
from zipfile import ZipFile
import json,sys,numpy as np
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno','economy')]
from offline_anvil import MACRO_HABITAT_POOLS,MACRO_HABITAT_SOURCES,macro_pool_columns,macro_pool_cells,parse_chunk,chunk_nbt
from macro_native_landmass_build import records,payload,encode,rebuild,zip_item,h,need,raw_states,region
from verify_early_nursery_world_combined import nursery_opts
BASE='ffd3e9faaafc5cabbcdbbc778c01ef3d0257aad78e0055f2718bb33364b1d259'
OLD='3a2d1b8e4192121a1d121a8d27169aef06af604a35e7d5f43096cc4795ab7434'
TOP='16e52906cb1ff6fb9d3d0e52f854d9a5fd65de59ac6eb06afec9e83ff7b0d82e'
D8=tuple((x,z) for x in (-1,0,1) for z in (-1,0,1) if x or z);D4=tuple((x,z) for x,z in D8 if not(x and z))
def coll(spec,T,x0,z0):
    name,X,Y,Z,_=spec;f=macro_pool_columns(spec);water=macro_pool_cells(spec);shore={(x+dx,z+dz) for x,z in f for dx,dz in D8}-f;rim2={(x+dx,z+dz) for x,z in shore for dx,dz in D8}-f-shore
    def top(x,z):return int(T[z-z0,x-x0])
    need(all(top(x,z)>=Y for x,z in shore),'actual shoreline cannot contain all source water '+name)
    edits={};floors={}
    for x,z in sorted(f):
        depth=sum((x,Y-d,z) in water for d in (0,1,2));floor=Y-depth;floors[x,z]=floor;need(top(x,z)>=Y,'actual macro top too low')
        for y in range(floor+1,top(x,z)+1):edits[x,y,z]='minecraft:water' if (x,y,z) in water else None
        edits[x,floor,z]='minecraft:clay' if name=='Willowreed Oxbow' else 'minecraft:andesite' if name=='Rimeglass Riffle' else 'minecraft:packed_ice'
    for x,z in sorted(shore|rim2):
        t=top(x,z);need(t>-999,'actual shore is void')
        if (x,z) in shore:
            edits[x,t,z]=('minecraft:clay' if (x+2*z)%5<3 else 'minecraft:moss_block') if name=='Willowreed Oxbow' else ('minecraft:andesite' if (x+z)%7<4 else 'minecraft:calcite') if name=='Rimeglass Riffle' else ('minecraft:packed_ice' if (x+z)%5<3 else 'minecraft:snow_block')
        elif (x+2*z)%7<3:edits[x,t,z]='minecraft:moss_block' if name=='Willowreed Oxbow' else 'minecraft:snow_block'
    # A dry approach never has an unsupported drop through the water:
    # verify actual pool bed, not water, within three vertical blocks.
    for x,z in shore:
        for dx,dz in D8:
            q=x+dx,z+dz
            if q in f:need(top(x,z)-floors[q]<=3,'unsafe exact dry-to-wet floor transition '+str((name,(x,z),q,top(x,z),floors[q])))
    return edits,{'pool':name,'sourceCells':len(water),'waterColumns':len(f),'shoreColumns':len(shore),'outerEcotoneColumns':len(rim2),'depthRange':[1,max(Y-v for v in floors.values())],'surfaceY':Y,'center':[X,Y,Z],'waterBounds':[min(x for x,z in f),min(z for x,z in f),max(x for x,z in f),max(z for x,z in f)],'runtimeActivated':False,'staticSourceOnly':True}
def build(base,old,raster,out):
    need(tuple(h(p.read_bytes()) for p in (base,old,raster))==(BASE,OLD,TOP),'wrong exact native source')
    d=np.load(raster);T=d['height'];X,Z=map(int,d['offset']);edits={};sites=[]
    for spec in MACRO_HABITAT_POOLS:
        e,site=coll(spec,T,X,Z);need(not edits.keys()&e.keys(),'pool overlap');edits.update(e);sites.append(site)
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),m in edits.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=m
    proof={};total=Counter()
    with ZipFile(base) as a,ZipFile(old) as o,ZipFile(out,'x') as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n)
            if n not in by:zip_item(dst,n,orig);continue
            ap=records(orig);op=records(o.read(n)) if n in o.namelist() else {};pack=dict(ap);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
            for i,j in by[n].items():
                need(i in ap and i not in op,'pool would alter original/mixed prior packet');cx,cz=rx*32+i%32,rz*32+i//32;opts={'extra_dry':frozenset({'moss_block'}),'macro_habitat_sources':True};before=parse_chunk(payload(ap[i]),cx,cz,**opts);after=dict(before)
                for p,m in j.items():
                    need(p in before,'source macro habitat edit not inside existing solid');v=before[p]
                    if m==v:continue
                    if m is None:del after[p];count['solidToAir']+=1
                    elif m=='minecraft:water':after[p]=m;count['solidToWater']+=1
                    else:after[p]=m;count['dryMaterialChanged']+=1
                pack[i]=encode(chunk_nbt(cx,cz,after,macro_habitat_sources=True));aa,bb=raw_states(ap[i]),raw_states(pack[i]);actual={p for p in aa.keys()|bb.keys() if aa.get(p)!=bb.get(p)};need(actual=={p for p in j if before.get(p)!=after.get(p)},'unexpected native change');
                for p in actual:
                    m=after.get(p);need(bb.get(p)==(None if m is None else {'Name':m,'Properties':{'level':'0'}} if m=='minecraft:water' else {'Name':m}),'wrong actual native state')
            raw=rebuild(orig,pack);need(records(raw)==pack and raw[4096:8192]==orig[4096:8192],'native packet/header changed');rows[n]['sha256']=h(raw);rows[n]['source_water']=rows[n].get('source_water',0)+count['solidToWater'];rows[n]['dry_blocks']-=count['solidToAir']+count['solidToWater'];zip_item(dst,n,raw);proof[n]={'packets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(raw),**count};total.update(count)
        need(total['solidToWater']==len(MACRO_HABITAT_SOURCES),'native exact source water census');meta['source_water']+=total['solidToWater'];meta['dry_blocks']-=total['solidToAir']+total['solidToWater'];rec={'schema':'origins/macro-habitat-pools/1','base':BASE,'sourceCells':len(MACRO_HABITAT_SOURCES),'pools':sites,'regions':proof,'changes':dict(total),'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False};meta['composition']['macroHabitatPools']=rec;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF static macro source water habitats; no live fishing, spawning, or authority.\n')
    return {'archive':h(out.read_bytes()),**rec}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','old','raster','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
