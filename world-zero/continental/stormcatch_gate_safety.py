"""Four exact additive native landing shoulders close Stormcatch gate side falls."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from offline_anvil import parse_chunk,chunk_nbt
from verify_early_nursery_world_combined import nursery_opts
from late_cold_shore_habitats import wide
from main_route_rock_relief import solids,guard_data
from verify_macro_late_landmarks import native_dry_graph,distances
from stormcatch_basin import BASE,CENTER,R,START
V1='e1d04ca50b9304aba5e82cff28a41e01e821a30969e49f7f3ddb3bb31bfe3501'
EDITS={(x,70,z):{'Name':'minecraft:andesite'}for x,z in ((1736,294),(1738,294),(1740,309),(1742,309))}
def proof(old,after):
    a,b=native_dry_graph(solids(old)),native_dry_graph(solids(after));d=distances(a,START);e=distances(b,START)
    newOld=(set(e)&set(a))-set(d);need(len(d)==3881 and len(set(d)-set(e))==36 and len(newOld)==18 and all(e[p]==v for p,v in d.items()if p in e),'old reachable gate graph differs')
    need(all(abs(p[0]-CENTER[0])<R and abs(p[2]-CENTER[1])<R for p in newOld),'new old ridge escaped isolated gate')
    boundary=sorted(p for p in d if abs(p[0]-CENTER[0])==R or abs(p[2]-CENTER[1])==R);need(len(boundary)==183,'old exact boundary scope differs')
    for p in boundary:
        aa,bb=distances(a,p),distances(b,p);need(all(aa.get(q)==bb.get(q)for q in boundary),'old exact boundary routes altered')
    oldXZ={p[::2]for p in old};traversed=[p for p in e if p not in d and p[::2]in oldXZ];need(len(traversed)==54,'actual gate ramp/rim stance scope differs')
    s=solids(after);probes=0
    for x,y,z in traversed:
        for i in(-1,0,1):
            for j in(-1,0,1):
                if not(i or j):continue
                probes+=1;xx,zz=x+i,z+j
                if (xx,y,zz)in s or(xx,y+1,zz)in s:continue
                need(any((xx,yy,zz)in s and s[xx,yy,zz]!='minecraft:water'for yy in range(y-4,y)),'actual new accessible gate side drop exceeds 3 blocks')
    return {'oldPriorBoundaryTerminals':183,'oldOrderedBoundaryDistancesExact':33489,'oldRampNonprotectedRemappedStances':36,'actualPreviouslyUnreachableOldGateRimStances':18,'actualNewGateStances':54,'actualD8FallSafetyProbes':probes,'actualUnsafeGateSideProbes':0}
def build(base,v1,guard,topo,out):
    need((h(base.read_bytes()),h(v1.read_bytes()))==(BASE,V1),'wrong exact basin and original')
    g=guard_data(guard,topo);by=defaultdict(lambda:defaultdict(dict))
    with ZipFile(base)as b,ZipFile(v1)as a:
        old=wide(b,*CENTER,R);r=wide(a,*CENTER,R)
    need(not EDITS.keys()&r.keys() and all(p[::2]not in g and r.get((p[0],p[1]-1,p[2]),{}).get('Name') not in (None,'minecraft:water')for p in EDITS),'actual exact rooted gate safety cells changed')
    review=proof(old,r|EDITS)
    for (x,y,z),s in EDITS.items():cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,y,z%16]=s['Name']
    proofRows={}
    with ZipFile(v1)as a,ZipFile(out,'x')as dst:
        m=json.loads(a.read('geometry-receipt.json'));rows=m['regions']
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'wrong exact previous region')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=0
            for idx,e in by[n].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                old0=parse_chunk(payload(op[idx]),cx,cz,**opts);need(not old0.keys()&e.keys(),'safety addition overwrites raw state')
                p[idx]=encode(chunk_nbt(cx,cz,old0|e,**{k:v for k,v in opts.items()if k!='extra_dry'}))
                aa,bb=raw_states(op[idx]),raw_states(p[idx]);need(all(bb.get(k)==s for k,s in aa.items())and bb.keys()-aa.keys()==e.keys()and all(bb[q]=={'Name':s}for q,s in e.items()),'safety raw state changed beyond exact supports')
                count+=len(e)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items()if i not in by[n]),'safety unrelated native packets changed')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count;zip_item(dst,n,rr);proofRows[n]={'changedPackets':sorted(by[n]),'newBlocks':count,'oldRegionSha':h(orig),'newRegionSha':h(rr)}
        m['dry_blocks']+=4;record={'schema':'origins/stormcatch-native-gate-safety/1','base':V1,'original':BASE,'actualFourRootedSupports':sorted(EDITS),'regions':proofRows,**review,'runtimeActivation':False,'visualApproval':False}
        m['composition']['stormcatchGateSafety']=record;zip_item(dst,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF Stormcatch native basin with four gate-side fall safety shoulders. No authority transfer.\n')
    with ZipFile(out)as a:new=wide(a,*CENTER,R)
    need(new==r|EDITS and proof(old,new)==review,'post-encoded actual gate safety proof differs')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('base','v1','guard','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
