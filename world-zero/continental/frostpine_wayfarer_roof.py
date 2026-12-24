"""Exact optional OFF Wayfarer roof refinement; no general shape authority."""
from frostpine_wayfarer_shelter import *
from contextlib import contextmanager
import offline_anvil as oa
V7='3a6233531c29778a57119169b3b6aaa2b14f95638524ac0ebdb48da7e8e31859'
def positions():
    out={}
    for v in range(-4,5):
        for u in range(-5,6):
            mat='dark_oak' if abs(u)==5 or abs(v)==4 else 'spruce'
            if v==0:key='minecraft:'+mat+'_slab[type=bottom,waterlogged=false]'
            else:key='minecraft:'+mat+'_stairs[facing='+('south'if v<0 else'north')+',half=bottom,shape=straight,waterlogged=false]'
            out[CX+u,Y+7-abs(v),CZ+v]=key
    need(len(out)==99,'exact Wayfarer roof census')
    return out
@contextmanager
def codec_scope():
    # Only this exact authored optional candidate, in isolated process.
    # No source-level broadened historic registry, no installed runtime.
    states=positions();old=dict(oa.LAMP_ROOF_STATES);keys=oa.LAMP_ROOF_KEYS;names=oa.LAMP_ROOF_NAMES
    need(len(old)==127 and not states.keys()&old.keys(),'legacy exact roof scope altered')
    oa.LAMP_ROOF_STATES={**old,**states};oa.LAMP_ROOF_KEYS=frozenset(oa.LAMP_ROOF_STATES.values());oa.LAMP_ROOF_NAMES=frozenset(k.split('[',1)[0]for k in oa.LAMP_ROOF_KEYS)
    try:yield states
    finally:oa.LAMP_ROOF_STATES=old;oa.LAMP_ROOF_KEYS=keys;oa.LAMP_ROOF_NAMES=names

def sculpt_roof(r,states):
    n=dict(r);snow=set()
    for p,key in states.items():
        need(r.get(p,{}).get('Name')in ('minecraft:dark_oak_planks','minecraft:spruce_planks'),'wrong prior exact roof cube')
        n[p]={'Name':key.split('[',1)[0],'Properties':oa.lamp_shape_properties(key)}
        above=p[0],p[1]+1,p[2]
        if r.get(above,{}).get('Name')=='minecraft:snow_block':snow.add(above);del n[above]
    need(len(snow)==14,'prior snow roof scope differs')
    return n,snow

def build(prior,out):
    need(h(prior.read_bytes())==V7,'wrong exact V7 authored shelter')
    with codec_scope()as states:
        with ZipFile(prior)as a:r=wide(a,*C,R)
        n,snow=sculpt_roof(r,states)
        edits={p:n.get(p)for p in set(states)|snow}
        before=native_dry_graph(solids(r));after=native_dry_graph(solids(n));d,e=distances(before,START),distances(after,START)
        # Conservative full-block occupancy graph is unchanged for every
        # prior reachable foot state; removed snow was inaccessible. The
        # scoped roof starts >=3 blocks above every adjacent dry footing.
        need(d==e and len(e)==34961,'native roof causes dry reach change')
        for x,y,z in states:
            near=[p for p in e if abs(p[0]-x)<=1 and abs(p[2]-z)<=1]
            need(all(y-p[1]>=2 for p in near),'actual partial roof base near high traversable stance')
        by=defaultdict(lambda:defaultdict(dict))
        for(x,y,z),v in edits.items():
            cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=(None if v is None else states[x,y,z])
        with ZipFile(prior)as a,ZipFile(out,'x')as dst:
            meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];results={}
            for name in sorted(rows):
                orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact candidate region')
                if name not in by:zip_item(dst,name,orig);continue
                op=records(orig);packets=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
                for idx,ed in by[name].items():
                    cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                    src=raw_states(op[idx]);cells=parse_chunk(payload(op[idx]),cx,cz,**opts)
                    for p,v in ed.items():
                        if v is None:del cells[p]
                        else:cells[p]=v
                    packets[idx]=encode(chunk_nbt(cx,cz,cells,**{k:v for k,v in opts.items()if k!='extra_dry'}));raw=raw_states(packets[idx])
                    need({q for q in raw.keys()|src.keys()if raw.get(q)!=src.get(q)}==ed.keys(),'actual exact partial roof raw delta differs')
                    for(x,y,z),v in ed.items():
                        want=n.get((cx*16+x,y,cz*16+z))
                        need(raw.get((x,y,z))==want,'exact partial roof state missing')
                    count['removed']+=len(src.keys()-raw.keys());count['shapes']+=len(ed)-len(src.keys()-raw.keys())
                rr=rebuild(orig,packets);need(records(rr)==packets and rr[4096:8192]==orig[4096:8192]and all(packets[i]==v for i,v in op.items()if i not in by[name]),'unrelated candidate native data changed')
                rows[name]['sha256']=h(rr);rows[name]['dry_blocks']-=count['removed'];zip_item(dst,name,rr)
                results[name]={'sourceRegion':h(orig),'targetRegion':h(rr),'changedPackets':sorted(by[name]),**count}
            need(sum(v['shapes']for v in results.values())==99 and sum(v['removed']for v in results.values())==14,'actual partial roof count mismatch')
            meta['dry_blocks']-=14;report={'schema':'origins/frostpine-wayfarers-rest-exact-shaped-roof/1','base':V7,'actualPartialRoofStates':[[*p,v]for p,v in sorted(states.items())],'actualPriorRoofSnowOnlyRemoved':sorted(snow),'actualPreviousReachableDistancesAllExact':len(e),'actualHistoricalAndTerrainCellsChanged':0,'regions':results,'nativeActivation':False,'visualApproval':False};meta['composition']['frostpineWayfarerExactShapeRoof']=report
            zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF exact native Wayfarer stairs and ridge slabs. No runtime or services.\n')
        with ZipFile(out)as a:actual=wide(a,*C,R)
        need(actual==n,'actual encoded partial roof native states differ')
        return {'archive':h(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('out',type=Path);print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
