"""Hand-authored asymmetric portico and extinguished chimney, OFF native."""
from frostpine_wayfarer_furnishing import *
V9='4dbd6304ccec118524b04fc130ac9403b9c4de6f0255cdbd7ed646f4d2b512d5'
def porch_shapes():
    q={(CX+u,88,CZ+v):'minecraft:dark_oak_slab[type=bottom,waterlogged=false]'for u in (6,7)for v in range(-2,3)}
    q.update({(CX-3,y,CZ+2):'minecraft:spruce_slab[type=top,waterlogged=false]'for y in(85,87)})
    return q
@contextmanager
def portico_codec():
    with furnished_codec()as oldf:
        old=dict(oa.LAMP_ROOF_STATES);keys=oa.LAMP_ROOF_KEYS;names=oa.LAMP_ROOF_NAMES;new=porch_shapes()
        need(len(old)==235 and len(new)==12 and not old.keys()&new.keys(),'exact independent prior shape scope altered')
        oa.LAMP_ROOF_STATES={**old,**new};oa.LAMP_ROOF_KEYS=frozenset(oa.LAMP_ROOF_STATES.values());oa.LAMP_ROOF_NAMES=frozenset(k.split('[',1)[0]for k in oa.LAMP_ROOF_KEYS)
        try:yield new
        finally:oa.LAMP_ROOF_STATES=old;oa.LAMP_ROOF_KEYS=keys;oa.LAMP_ROOF_NAMES=names
def sculpt_portico(r,new):
    n=dict(r);ed={}
    def put(u,y,v,m):
        p=CX+u,y,CZ+v;n[p]={'Name':'minecraft:'+m};ed[p]='minecraft:'+m
    def rem(u,y,v):
        p=CX+u,y,CZ+v;need(p in n,'missing exact prior removable state');del n[p];ed[p]=None
    # Roofed weather vestibule: offset post depths and a continuous
    # horizontal beam, held above the player's clear entrance.
    for u,v,lo in ((7,-2,85),(6,2,84)):
        for q in range(lo,88):put(u,q,v,'stripped_spruce_log')
    for v in range(-2,3):put(6,87,v,'dark_oak_planks')
    for v in(-2,2):
        put(5,86,v,'dark_oak_planks');put(5,87,v,'dark_oak_planks')
    # One secondary brace, not symmetrical repeated decoration.
    put(7,87,-1,'dark_oak_planks')
    for p,key in new.items():
        need(p not in r,'new scoped porch/shelf partial overlaps prior')
        n[p]={'Name':key.split('[',1)[0],'Properties':oa.lamp_shape_properties(key)};ed[p]=key
    # Extinguished masonry hearth behind the west windward room wall.
    # The 3x3 shaft shell is tapered by the natural native roof junction;
    # its one-cell aperture is deliberately not a player passage.
    for u,v,lo in [(-6,v,84)for v in(-3,-2,-1)]+[(-5,-3,84),(-5,-1,84)]+[(-4,v,88)for v in(-3,-2,-1)]:
        for y in range(lo,94):
            # Continuous dark lower masonry, pale frost-weathered course,
            # darker soot-stained upper cap visible above the ridge.
            mat='stone_bricks' if y<90 else'tuff_bricks'
            if y in (84,85)and(u,v)!=(-4,-2):mat='polished_tuff'
            if y==91 and v!=-2:mat='andesite'
            if y==93:mat='polished_andesite'
            put(u,y,v,mat)
    # Real hollow flue, one roof stair removed only within stem.
    rem(-5,89,-2)
    rem(-4,84,-2)
    rem(-3,84,-2) # one former bench end makes room for the hearth mouth
    put(-4,83,-2,'blackstone');put(-5,83,-2,'blackstone')
    for v in(-3,-1):put(-4,85,v,'stone_bricks')
    # Worn irregular threshold, intentionally not a flat immaculate strip.
    for u,v,m in [(5,-1,'andesite'),(6,0,'tuff'),(8,1,'andesite'),(10,0,'tuff'),(12,0,'andesite')]:
        ys=[y for x,y,z in r if(x,z)==(CX+u,CZ+v)and y<=85]
        need(ys,'unknown native threshold ground');put(u,max(ys),v,m)
    return n,ed
def proof(r,n):
    g=native_dry_graph(solids(r));b=native_dry_graph(solids(n));d,e=distances(g,START),distances(b,START)
    changed={p for p in d.keys()|e.keys()if d.get(p)!=e.get(p)}
    need(all(-7<=p[0]-CX<=9 and abs(p[2]-CZ)<=6 for p in changed),'native route change escaped exact shelter apron')
    # At no point can a full-height player enter the shaft. Interior
    # opening is one-high; shaft enclosed by solid walls on every level.
    s=solids(n);lo=84;hi=93
    for y in range(lo,hi+1):
        need((CX-5,y,CZ-2)not in s,'flue shaft no longer hollow')
        for u,v in ((-6,-2),(-5,-3),(-5,-1),(-4,-2)):
            if(y,u,v)==(84,-4,-2):continue
            need((CX+u,y,CZ+v)in s,'flue shell missing actual cell')
    need((CX-5,84,CZ-2)not in e and (CX-5,85,CZ-2)not in e,'actual hazardous hearth shaft accessible')
    exact=[(-1693,84,-660),(-1691,84,-659),(-1695,84,-659),(-1688,84,-660)]
    need(all(d[p]==e[p]for p in exact),'original shelter witness changed')
    bad=[];probes=0
    for x,y,z in e:
        if abs(x-CX)>12 or abs(z-CZ)>9:continue
        for i,j in D8:
            xx,zz=x+i,z+j;probes+=1
            if (xx,y,zz)in s or(xx,y+1,zz)in s:continue
            if not any((xx,q,zz)in s for q in range(y-4,y)):bad.append((x,y,z,i,j))
    need(not bad,'actual unsupported shelter foot interval')
    return {'actualPriorReachableStances':len(d),'actualCurrentReachableStances':len(e),'actualChangedShelterApronOnlyFootStates':len(changed),'actualOriginalInteriorAndEntranceDistances':[e[p]for p in exact],'actualHollowFlueCells':10,'actualLocalD8Probes':probes,'actualLocalD8UnsafeFalls':0}
def build(prior,out):
    need(h(prior.read_bytes())==V9,'wrong exact furnished shelter')
    with portico_codec()as new:
        with ZipFile(prior)as a:r=wide(a,*C,R)
        n,ed=sculpt_portico(r,new);ed={p:v for p,v in ed.items()if n.get(p)!=r.get(p)}
        p=proof(r,n);added=n.keys()-r.keys();removed=r.keys()-n.keys()
        # No detached structure. Check actual added masonry/post roots.
        seen={q for q in added if any((q[0]+i,q[1]+j,q[2]+k)in r and(q[0]+i,q[1]+j,q[2]+k)not in removed for i,j,k in D6)};queue=deque(seen)
        while queue:
            x,y,z=queue.popleft()
            for i,j,k in D6:
                q=x+i,y+j,z+k
                if q in added and q not in seen:seen.add(q);queue.append(q)
        need(seen==added,'actual detached structure addition')
        by=defaultdict(lambda:defaultdict(dict))
        for(x,y,z),v in ed.items():
            cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
        with ZipFile(prior)as a,ZipFile(out,'x')as dst:
            meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];results={}
            for name in sorted(rows):
                orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong prior actual region')
                if name not in by:zip_item(dst,name,orig);continue
                op=records(orig);packets=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
                for idx,ed0 in by[name].items():
                    cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                    src=raw_states(op[idx]);cells=parse_chunk(payload(op[idx]),cx,cz,**opts)
                    for q,v in ed0.items():
                        if v is None:del cells[q]
                        else:cells[q]=v
                    packets[idx]=encode(chunk_nbt(cx,cz,cells,**{k:v for k,v in opts.items()if k!='extra_dry'}));raw=raw_states(packets[idx])
                    need({q for q in src.keys()|raw.keys()if src.get(q)!=raw.get(q)}==ed0.keys(),'wrong actual portico raw changes')
                    for x,y,z in ed0:need(raw.get((x,y,z))==n.get((cx*16+x,y,cz*16+z)),'wrong actual portico raw state')
                    count['added']+=len(raw.keys()-src.keys());count['removed']+=len(src.keys()-raw.keys());count['materials']+=len(ed0)-len(raw.keys()-src.keys())-len(src.keys()-raw.keys())
                rr=rebuild(orig,packets);need(records(rr)==packets and rr[4096:8192]==orig[4096:8192] and all(packets[i]==v for i,v in op.items()if i not in by[name]),'unrelated packet changed')
                rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added']-count['removed'];zip_item(dst,name,rr);results[name]={'sourceRegion':h(orig),'targetRegion':h(rr),'changedPackets':sorted(by[name]),**count}
            need(sum(v['added']for v in results.values())==len(added)and sum(v['removed']for v in results.values())==len(removed),'actual encoded census mismatch')
            meta['dry_blocks']+=len(added)-len(removed)
            removedShapes=[[*q,v]for q,v in oa.LAMP_ROOF_STATES.items()if q in r and r[q].get('Properties')and (q not in n or n[q]!=r[q])]
            report={'schema':'origins/frostpine-wayfarers-rest-portico-flue/1','base':V9,'actualNewRootedNativeVoxels':len(added),'actualPriorCandidateOnlyRemovedBlocks':len(removed),'actualPriorCandidateOnlyMaterialChanges':len(ed)-len(added)-len(removed),'actualReplacedRoofAndBenchShapeStates':removedShapes,'actualAddedPorchAndShelfShapeStates':[[*q,v]for q,v in sorted(new.items())],**p,'regions':results,'nativeActivation':False,'visualApproval':False}
            meta['composition']['frostpineWayfarerPortico']=report;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF native asymmetric porch, extinguished physical chimney/flue and worn threshold. No runtime authority.\n')
        with ZipFile(out)as a:actual=wide(a,*C,R)
        need(actual==n and proof(r,actual)==p,'actual encoded porch/flue proof differs')
        return {'archive':h(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('out',type=Path);print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
