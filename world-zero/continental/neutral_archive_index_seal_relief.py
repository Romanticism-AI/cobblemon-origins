"""Separate OFF sculptural three-seal relief on the existing native neutral tablet."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import parse_chunk,chunk_nbt
from late_cold_shore_habitats import wide
from main_route_rock_relief import solids
from verify_macro_late_landmarks import native_dry_graph,distances
from verify_thunderhead_dreepy_hover_envelope import BASE
COURT=(42,81,17)
D6=((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
def plan(raw):
    edits={}
    def put(x,y,z,m):edits[x,y,z]={'Name':'minecraft:'+m}
    for z in (-7,-6):
        for y in range(84,90):
            for x in range(39,46):
                if (x,y,z) not in raw:continue
                m='tuff_bricks' if (x+y)%4 else 'polished_tuff'
                if x in (39,45) or y==84:m='stone_bricks'
                if y==88 and x==40:m='calcite'
                if x==42 and y>=87:m='polished_tuff'
                put(x,y,z,m)
    # Three deliberately offset vertical records: an ice shard, a copper
    # conductor and dark basalt. Avoid paired eyes / a center mouth.
    # Distinct ledges are grounded on the old tablet and read on BOTH sides.
    for z in (-5,-8):
        for x,y,m in [(40,85,'polished_tuff'),(40,86,'blue_ice'),(40,87,'packed_ice'),(40,88,'calcite'),
                      (41,85,'tuff_bricks'),(41,86,'stone_bricks'),(41,87,'stone_bricks'),
                      (42,85,'polished_tuff'),(42,86,'copper_block'),(42,87,'copper_block'),(42,88,'copper_block'),(42,89,'calcite'),
                      (43,85,'tuff_bricks'),(43,86,'stone_bricks'),(43,87,'stone_bricks'),(43,88,'tuff_bricks'),
                      (44,85,'smooth_basalt'),(44,86,'blackstone'),(44,87,'polished_tuff')]:
            put(x,y,z,m)
    # Uneven fractured crown: stone core, pale surviving cap, no levitating blocks.
    for x,y,z,m in [(41,90,-7,'polished_tuff'),(42,90,-7,'stone_bricks'),(42,90,-6,'calcite'),(42,91,-7,'stone_bricks'),(42,91,-6,'polished_tuff')]:
        put(x,y,z,m)
    edits={p:v for p,v in edits.items() if raw.get(p)!=v}
    added=set(edits)-raw.keys();changed=set(edits)&raw.keys()
    need(len(added)==43 and len(changed)==61,'old existing tablet material/occupancy differs')
    roots={p for p in added if any((p[0]+i,p[1]+j,p[2]+k) in raw for i,j,k in D6)}
    seen=set(roots);front=list(roots)
    while front:
        p=front.pop()
        for i,j,k in D6:
            q=(p[0]+i,p[1]+j,p[2]+k)
            if q in added and q not in seen:seen.add(q);front.append(q)
    need(seen==added,'new relief contains unrooted sculpture voxel')
    oldGraph=native_dry_graph(solids(raw));newGraph=native_dry_graph(solids(raw|edits));a=distances(oldGraph,COURT);b=distances(newGraph,COURT)
    need(a==b and len(a)==3615 and all(set(oldGraph[p])==set(newGraph[p]) for p in a),'sculpture changes any reachable local dry stance/edge')
    return edits,{'actualNativeAddedBlocks':len(added),'actualExistingNativeMaterialsChanged':len(changed),'actualRootedNewVoxels':len(seen),'actualNewVoxelRootContacts':len(roots),'allPriorCourtConnectedStancesAndAdjacencyExact':len(a),'actualNativeConnectedArrival':COURT,'runtimeActivated':False,'visualApproval':False,'stage33AuthorityRepinned':False}
def build(base,out):
    need(h(base.read_bytes())==BASE,'wrong exact base')
    with ZipFile(base) as old:
        raw=wide(old,42,-5,30);edits,review=plan(raw)
    by=defaultdict(lambda:defaultdict(dict))
    for (x,y,z),s in edits.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s['Name']
    proof={}
    with ZipFile(base)as old,ZipFile(out,'x')as dst:
        meta=json.loads(old.read('geometry-receipt.json'));rows=meta['regions']
        need(meta['composition']['neutralArchiveArchitectureV2']['name']=='Broken Index Court','wrong original architecture identity')
        for n in sorted(rows):
            orig=old.read(n);need(h(orig)==rows[n]['sha256'],'old exact region digest mismatch')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
            for idx,j in by[n].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32
                opts={'macro_woodland':True};before=parse_chunk(payload(op[idx]),cx,cz,extra_dry={'moss_block'},**opts);after=before|j
                p[idx]=encode(chunk_nbt(cx,cz,after,**opts));a,b=raw_states(op[idx]),raw_states(p[idx])
                actual={k for k in a.keys()|b.keys() if a.get(k)!=b.get(k)}
                need(actual==set(j),'unreviewed raw native geometry states changed')
                count['added']+=len(b)-len(a);count['materialChanges']+=len(actual)-(len(b)-len(a))
            native=rebuild(orig,p);need(records(native)==p and native[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items() if i not in by[n]),'unrelated packet or timestamp changed')
            rows[n]['sha256']=h(native);rows[n]['dry_blocks']+=count['added'];zip_item(dst,n,native);proof[n]={'changedPackets':sorted(by[n]),'oldRegionSha':h(orig),'newRegionSha':h(native),**count}
        need(sum(p['added'] for p in proof.values())==review['actualNativeAddedBlocks'] and sum(p['materialChanges'] for p in proof.values())==review['actualExistingNativeMaterialsChanged'],'encoded sculpture census differs')
        meta['dry_blocks']+=review['actualNativeAddedBlocks'];record={'schema':'origins/neutral-archive-index-seal-relief/2','base':BASE,'name':'Broken Index Court','actualRawEdits':[[p,s]for p,s in sorted(edits.items())],'regions':proof,**review}
        meta['composition']['neutralArchiveIndexSealRelief']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF actual neutral Archive three-seal stone relief. No gameplay or authority.\n')
    with ZipFile(out)as z:need(wide(z,42,-5,30)==raw|edits,'actual independent native sculpture readback differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('base',type=Path);p.add_argument('out',type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
