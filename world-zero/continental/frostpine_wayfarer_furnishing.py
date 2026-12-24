"""Hand-authored glacial weather shelter interior, native OFF candidate."""
from frostpine_wayfarer_roof import *
V8='6b8149d0382586fbd392cab60fe0f0d648957a2cccdfb365f2f14da8bb8e528a'
def furniture():
    # Two four-block low sitting benches and one wall-supported chart shelf.
    q={(CX+u,Y,CZ-2):'minecraft:dark_oak_slab[type=bottom,waterlogged=false]'for u in(-3,-2,-1,0)}
    q.update({(CX+u,Y,CZ+2):'minecraft:dark_oak_slab[type=bottom,waterlogged=false]'for u in(0,1,2,3)})
    q[CX-3,Y+1,CZ]='minecraft:spruce_slab[type=top,waterlogged=false]'
    return q
@contextmanager
def furnished_codec():
    with codec_scope() as roof:
        old=dict(oa.LAMP_ROOF_STATES);keys=oa.LAMP_ROOF_KEYS;names=oa.LAMP_ROOF_NAMES;new=furniture()
        need(not old.keys()&new.keys() and len(new)==9,'overlapping old shape permissions')
        oa.LAMP_ROOF_STATES={**old,**new};oa.LAMP_ROOF_KEYS=frozenset(oa.LAMP_ROOF_STATES.values());oa.LAMP_ROOF_NAMES=frozenset(k.split('[',1)[0]for k in oa.LAMP_ROOF_KEYS)
        try:yield new
        finally:oa.LAMP_ROOF_STATES=old;oa.LAMP_ROOF_KEYS=keys;oa.LAMP_ROOF_NAMES=names

def sculpt(r,new):
    n=dict(r);ed={}
    for p,key in new.items():
        need(p not in r,'furniture would overwrite existing geometry')
        n[p]={'Name':key.split('[',1)[0],'Properties':oa.lamp_shape_properties(key)};ed[p]=key
    # Two cold light crystals nested in the masonry, one roofed rear
    # chart marker. No light claim until actual native client verification.
    for u,y,v,m,old in [(4,Y+3,0,'sea_lantern','calcite'),(-4,Y+2,0,'sea_lantern','stone_bricks'),(-4,Y+2,-1,'calcite','stone_bricks'),(-4,Y+2,1,'calcite','stone_bricks'),(-4,Y+3,0,'copper_block','polished_andesite')]:
        p=CX+u,y,CZ+v;need(r.get(p,{}).get('Name')=='minecraft:'+old,'wrong exact old wall decoration')
        n[p]={'Name':'minecraft:'+m};ed[p]='minecraft:'+m
    return n,ed
def routes(r,n):
    b=native_dry_graph(solids(r));g=native_dry_graph(solids(n));d,e=distances(b,START),distances(g,START)
    # All changes are confined to interior footsteps and shelf/bench
    # surfaces. No new exterior route or missing entrance/old grove route.
    changed={p for p in d.keys()|e.keys()if d.get(p)!=e.get(p)}
    need(all(abs(p[0]-CX)<4 and abs(p[2]-CZ)<3 for p in changed),'actual exterior route distance altered')
    exact=[(-1693,84,-660),(-1691,84,-659),(-1695,84,-659),(-1688,84,-660)]
    need(all(d[p]==e[p]for p in exact),'actual interior witness distances changed')
    s=solids(n);bad=[]
    for x,y,z in e:
        if abs(x-CX)>7 or abs(z-CZ)>5:continue
        for i,j in D8:
            xx,zz=x+i,z+j
            if (xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s for q in range(y-4,y)):bad.append((x,y,z,i,j))
    need(not bad,'actual unsupported shelter foot interval')
    return {'actualPriorReachableStances':len(d),'actualCurrentReachableStances':len(e),'actualChangedInteriorOnlyFootStates':sorted(changed),'actualExteriorReachDistancesExact':len(d)-len(changed&d.keys()),'actualThreeOriginalInteriorAndEntranceDistances':[e[p]for p in exact],'actualLocalD8UnsafeFalls':0}
def build(prior,out):
    need(h(prior.read_bytes())==V8,'wrong exact prior shaped roof')
    with furnished_codec()as new:
        with ZipFile(prior)as a:r=wide(a,*C,R)
        n,ed=sculpt(r,new);proof=routes(r,n)
        by=defaultdict(lambda:defaultdict(dict))
        for(x,y,z),v in ed.items():
            cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
        with ZipFile(prior)as a,ZipFile(out,'x')as dst:
            meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];results={}
            for name in sorted(rows):
                orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong actual prior region')
                if name not in by:zip_item(dst,name,orig);continue
                op=records(orig);packets=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
                for idx,ed0 in by[name].items():
                    cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                    src=raw_states(op[idx]);cells=parse_chunk(payload(op[idx]),cx,cz,**opts);cells.update(ed0)
                    packets[idx]=encode(chunk_nbt(cx,cz,cells,**{k:v for k,v in opts.items()if k!='extra_dry'}));raw=raw_states(packets[idx])
                    need({q for q in src.keys()|raw.keys()if src.get(q)!=raw.get(q)}==ed0.keys(),'unexpected actual furniture raw changes')
                    for x,y,z in ed0:need(raw.get((x,y,z))==n.get((cx*16+x,y,cz*16+z)),'actual exact furniture state differs')
                    count['added']+=len(raw.keys()-src.keys());count['materials']+=len(ed0)-len(raw.keys()-src.keys())
                rr=rebuild(orig,packets);need(records(rr)==packets and rr[4096:8192]==orig[4096:8192] and all(packets[i]==v for i,v in op.items()if i not in by[name]),'unrelated packet differs')
                rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added'];zip_item(dst,name,rr);results[name]={'sourceRegion':h(orig),'targetRegion':h(rr),'changedPackets':sorted(by[name]),**count}
            need(sum(v['added']for v in results.values())==9 and sum(v['materials']for v in results.values())==5,'native furniture delta census differs')
            meta['dry_blocks']+=9;report={'schema':'origins/frostpine-wayfarers-rest-furnishing/1','base':V8,'actualBenches':8,'actualWallChartShelf':1,'actualCrystals':2,'actualMasonryInsetChanges':5,'actualFurnitureNativeStates':[[*p,v]for p,v in sorted(ed.items())],**proof,'regions':results,'nativeActivation':False,'visualApproval':False,'nativeLightingVerified':False};meta['composition']['frostpineWayfarerFurnishing']=report
            zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native Wayfarer benches, chart shelf and two cold crystal light-bearing blocks. No active service.\n')
        with ZipFile(out)as a:actual=wide(a,*C,R)
        need(actual==n and routes(r,actual)==proof,'actual encoded furniture native proof differs')
        return {'archive':h(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('out',type=Path);print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
