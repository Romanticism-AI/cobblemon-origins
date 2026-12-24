"""Two official hanging soul lanterns with real full timber support; OFF."""
from frostpine_wayfarer_portico import *
V10='b2482e347ccbee2f95e45cd162cbd10f3ea1927d02f825196f29c47869e2bbbc'
LANTERNS={(-1687,87,-661):'minecraft:soul_lantern[hanging=true,waterlogged=false]',(-1693,86,-660):'minecraft:soul_lantern[hanging=true,waterlogged=false]'}
@contextmanager
def lantern_codec():
    with portico_codec():
        old=dict(oa.LAMP_ROOF_STATES);keys=oa.LAMP_ROOF_KEYS;names=oa.LAMP_ROOF_NAMES
        need(not old.keys()&LANTERNS.keys(),'overlapping exact lantern scope')
        oa.LAMP_ROOF_STATES={**old,**LANTERNS};oa.LAMP_ROOF_KEYS=frozenset(oa.LAMP_ROOF_STATES.values());oa.LAMP_ROOF_NAMES=frozenset(k.split('[',1)[0]for k in oa.LAMP_ROOF_KEYS)
        try:yield
        finally:oa.LAMP_ROOF_STATES=old;oa.LAMP_ROOF_KEYS=keys;oa.LAMP_ROOF_NAMES=names

def sculpt(r):
    n=dict(r);ed={}
    def set(p,v):
        n[p]={'Name':v.split('[',1)[0],**({'Properties':oa.lamp_shape_properties(v)}if '['in v else{})};ed[p]=v
    for p,m in [((-1689,87,-660),'minecraft:calcite'),((-1697,86,-660),'minecraft:stone_bricks')]:
        need(r.get(p)=={'Name':'minecraft:sea_lantern'},'prior candidate cube light differs');set(p,m)
    # One of the existing porch cover slabs is strengthened to full timber
    # immediately above the hanging lamp. Existing beam cell becomes lamp.
    need(r[(-1687,88,-661)]['Name']=='minecraft:dark_oak_slab'and r[(-1687,87,-661)]['Name']=='minecraft:dark_oak_planks','prior exact porch support differs')
    set((-1687,88,-661),'minecraft:dark_oak_planks')
    # Continuous timber tie-beam across the interior, physically seated
    # between the original full masonry walls, well above clear seats.
    for v in range(-2,3):
        p=CX,87,CZ+v;need(p not in r,'interior timber tie collides with prior state');set(p,'minecraft:dark_oak_planks')
    for p,key in LANTERNS.items():set(p,key)
    return n,ed
def verify(r,n):
    s=solids(n);a=native_dry_graph(solids(r));b=native_dry_graph(s);d,e=distances(a,START),distances(b,START)
    need(d==e and len(e)==34952,'actual original dry foot states or distances changed')
    for x,y,z in LANTERNS:
        need(n.get((x,y+1,z))=={'Name':'minecraft:dark_oak_planks'},'real hanging lantern upper full support missing')
        # Conservative head clearance uses entire cell, stricter than
        # stock lantern body [5,1,5] to [11,8,11] + top [6,8,6]..[10,10,10].
        for p in e:
            if abs(p[0]-x)<=1 and abs(p[2]-z)<=1:need(y-p[1]>=2,'hanging item obstructs player clearance')
    need(all(n.get((CX,87,CZ+v))=={'Name':'minecraft:dark_oak_planks'}for v in range(-2,3))and all((CX,87,CZ+v)in s for v in(-3,3)),'interior tie-beam end support missing')
    return {'actualOriginalFootStateDistancesAllExact':len(e),'actualHangingLanternUpperFullBlocks':[[x,y+1,z]for x,y,z in LANTERNS],'conservativeMinVerticalLanternCellClearance':2,'actualNativeLightEngineObserved':False}
def build(prior,out):
    need(h(prior.read_bytes())==V10,'wrong exact baseline portico')
    with lantern_codec():
        with ZipFile(prior)as a:r=wide(a,*C,R)
        n,ed=sculpt(r);p=verify(r,n);by=defaultdict(lambda:defaultdict(dict))
        for(x,y,z),v in ed.items():
            cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=v
        with ZipFile(prior)as a,ZipFile(out,'x')as dst:
            meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions'];results={}
            for name in sorted(rows):
                orig=a.read(name);need(h(orig)==rows[name]['sha256'],'wrong exact actual input region')
                if name not in by:zip_item(dst,name,orig);continue
                op=records(orig);packets=dict(op);rx,rz=map(int,name[9:-4].split('.'));count=Counter()
                for idx,ed0 in by[name].items():
                    cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                    src=raw_states(op[idx]);cells=parse_chunk(payload(op[idx]),cx,cz,**opts);cells.update(ed0)
                    packets[idx]=encode(chunk_nbt(cx,cz,cells,**{k:v for k,v in opts.items()if k!='extra_dry'}));raw=raw_states(packets[idx])
                    need({q for q in src.keys()|raw.keys()if src.get(q)!=raw.get(q)}==ed0.keys(),'unexpected native lantern raw delta')
                    for x,y,z in ed0:need(raw.get((x,y,z))==n.get((cx*16+x,y,cz*16+z)),'actual native lantern raw state differs')
                    count['added']+=len(raw.keys()-src.keys());count['materials']+=len(ed0)-len(raw.keys()-src.keys())
                rr=rebuild(orig,packets);need(records(rr)==packets and rr[4096:8192]==orig[4096:8192]and all(packets[i]==v for i,v in op.items()if i not in by[name]),'unrelated native packet changed')
                rows[name]['sha256']=h(rr);rows[name]['dry_blocks']+=count['added'];zip_item(dst,name,rr);results[name]={'sourceRegion':h(orig),'targetRegion':h(rr),'changedPackets':sorted(by[name]),**count}
            need(sum(v['added']for v in results.values())==6 and sum(v['materials']for v in results.values())==4,'wrong native lantern/beam census')
            meta['dry_blocks']+=6
            report={'schema':'origins/frostpine-wayfarers-rest-native-hanging-lanterns/1','base':V10,'actualNewNativeBlocks':6,'actualPriorCandidateOnlyReplacements':4,'exactLanternStates':[[*q,v]for q,v in LANTERNS.items()],**p,'regions':results,'nativeActivation':False,'visualApproval':False}
            meta['composition']['frostpineWayfarerLanterns']=report;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF two actual hanging soul lantern states with full timber beam support. No runtime authority.\n')
        with ZipFile(out)as a:actual=wide(a,*C,R)
        need(actual==n and verify(r,actual)==p,'actual encoded hanging lantern state/clearance differs')
        return {'archive':h(out.read_bytes()),**report}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('prior',type=Path);p.add_argument('out',type=Path);print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
