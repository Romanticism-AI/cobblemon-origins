"""Root all strictly measured historical Stormcatch perimeter undercuts, OFF."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform','zapdos','moltres','wildlife','wildlife/renewable_population','articuno','economy')]
from macro_native_landmass_build import h,need,region,records,payload,encode,rebuild,zip_item,raw_states
from main_route_rock_relief import guard_data
from offline_anvil import parse_chunk,chunk_nbt
from verify_early_nursery_world_combined import nursery_opts
V4='8730bb8765c1ad7eb9960a88254cac2945db1331154367e4098af393f698b5fa'
DIAG='321d09e5f9ffe12b60dd8db9156799096da7b7756a09ed03557946ec3d2db922'
def build(parent,diagnostic,guards,topo,out):
    need((h(parent.read_bytes()),h(diagnostic.read_bytes()))==(V4,DIAG),'wrong exact parent/strict raw diagnostic')
    dg=json.loads(diagnostic.read_bytes());g=guard_data(guards,topo);cols=defaultdict(list)
    for x,y,z,i,j in dg['actualUnsafeD8']:cols[x+i,z+j].append(y)
    need(sum(map(len,cols.values()))==714 and len(cols)==314 and not cols.keys()&g,'unsafe/guard census differs')
    by=defaultdict(lambda:defaultdict(dict))
    for(x,z),y in cols.items():
        cx,cz=x//16,z//16;by[region(cx,cz)][cx%32+32*(cz%32)][x%16,z%16]=y
    proof={};allColumns=[]
    with ZipFile(parent)as a,ZipFile(out,'x')as dst:
        meta=json.loads(a.read('geometry-receipt.json'));rows=meta['regions']
        for n in sorted(rows):
            orig=a.read(n);need(h(orig)==rows[n]['sha256'],'wrong actual parent region')
            if n not in by:zip_item(dst,n,orig);continue
            op=records(orig);p=dict(op);rx,rz=map(int,n[9:-4].split('.'));count=Counter()
            for idx,e in by[n].items():
                cx,cz=rx*32+idx%32,rz*32+idx//32;aa=raw_states(op[idx])
                opts=nursery_opts(cx,cz);opts.update(macro_woodland=True,macro_habitat_sources=True,moltres_cool_sources=True,macro_vista_logs=True,late_cold_shore_sources=True,lamp_roof_shapes=True,reedlock_sedge_sources=True)
                before=parse_chunk(payload(op[idx]),cx,cz,**opts);after=dict(before);edits={}
                occupants=defaultdict(dict)
                for (x,y,z),s in aa.items():occupants[x,z][y]=s
                for (x,z),probe in e.items():
                    ys=occupants[x,z];need(bool(ys) and all(v['Name']in ('minecraft:stone','minecraft:andesite','minecraft:tuff','minecraft:moss_block')for v in ys.values()),'old rim foundation is not historical rock-only column')
                    # The native old column begins ABOVE all relevant
                    # player envelopes. Fill down to base of the adjacent
                    # 20-layer basin floor, without modifying any old state.
                    first=min(ys);last=max(ys);lo=min(probe)-19
                    need(first>max(probe)+2 and lo<first and set(ys)==set(range(first,last+1)),'old elevated column does not match strict gap')
                    for y in range(lo,first):
                        q=x,y,z;need(q not in aa,'occupied foundation target')
                        m='minecraft:stone' if y<first-4 else 'minecraft:andesite' if (x+z+y)%5<3 else 'minecraft:tuff'
                        edits[q]={'Name':m};after[q]=m
                    allColumns.append((cx*16+x,cz*16+z,lo,first,last,len(probe)))
                p[idx]=encode(chunk_nbt(cx,cz,after,**{k:v for k,v in opts.items()if k!='extra_dry'}));bb=raw_states(p[idx])
                need(aa.keys()<=bb.keys() and all(bb[q]==v for q,v in aa.items())and bb.keys()-aa.keys()==edits.keys()and all(bb[q]==v for q,v in edits.items()),'old raw altered or added foundation mismatch')
                count['added']+=len(edits)
            rr=rebuild(orig,p);need(records(rr)==p and rr[4096:8192]==orig[4096:8192] and all(p[i]==v for i,v in op.items()if i not in by[n]),'unrelated native packet altered')
            rows[n]['sha256']=h(rr);rows[n]['dry_blocks']+=count['added'];zip_item(dst,n,rr);proof[n]={'changedPackets':sorted(by[n]),'sourceRegion':h(orig),'targetRegion':h(rr),**count}
        total=sum(v['added']for v in proof.values());need(len(allColumns)==314 and total==sum(first-lo for x,z,lo,first,last,k in allColumns),'actual exact foundation additions differ')
        meta['dry_blocks']+=total
        record={'schema':'origins/stormcatch-strict-perimeter-rooting/1','base':V4,'diagnostic':DIAG,'actualFormerUnsafeD8Probes':714,'actualHistoricalRimColumnsRooted':len(allColumns),'actualAddedNativeBlocks':total,'actualHistoricalRawStatesUnchanged':True,'actualAllFoundationColumnsRootedToExistingNativeRock':True,'actualAllOldColumnTopsUnchanged':True,'actualProtectedColumnsTouched':0,'actualColumnWitnesses':sorted(allColumns),'regions':proof,'strictWholePerimeterReadbackRequired':True,'runtimeActivation':False,'visualApproval':False}
        meta['composition']['stormcatchStrictPerimeterRooting']=record;zip_item(dst,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n');zip_item(dst,'README.txt',b'OFF exact root correction for historically floating perimeter shell geometry.\n')
    return {'archive':h(out.read_bytes()),**record}
if __name__=='__main__':
    p=ArgumentParser()
    for k in ('parent','diagnostic','guards','topo','out'):p.add_argument(k,type=Path)
    print(json.dumps(build(**vars(p.parse_args())),sort_keys=True,indent=2))
