"""Independent exact V5 native raw additions and global rooted/open route proof."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json
import verify_corridor_entrance_materials as v4
from verify_broad_corridor_landforms import h,need,raw_states,records
V4=v4.FULL
FULL='41850ef902fabff4d4a7724025c59e44319995e19a267d72e594305cb2cee55a'
def raw5(old,parent,candidate,new):
    with ZipFile(old) as a,ZipFile(parent) as b,ZipFile(candidate) as c:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (b,c));r=y['composition']['midCorridorSilhouetteFeatures'];carried=dict(y['composition']);carried.pop('midCorridorSilhouetteFeatures')
        need(carried==x['composition'] and x['regions'].keys()==y['regions'].keys(),'V5 lineage mismatch');actual={n for n in x['regions'] if b.read(n)!=c.read(n)};need(actual==r['regions'].keys(),'V5 unexpected region')
        added=oldRaw=0;materials={realm:Counter() for realm in new}
        for n in sorted(actual):
            ap,bp,cp=(records(z.read(n)) for z in (a,b,c));need(bp.keys()==cp.keys(),'V5 packet roster altered');rx,rz=map(int,n[9:-4].split('.'));diff={i for i in bp if bp[i]!=cp[i]};need(diff==set(r['regions'][n]['changedPackets']),'V5 changed packet identities differ')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;aa=raw_states(ap[i]) if i in ap else {};bb,cc=raw_states(bp[i]),raw_states(cp[i]);need(all(cc.get(q)==v for q,v in bb.items()),'V5 edited earlier exact native state');need(all(cc.get(q)==v for q,v in aa.items()),'V5 edited original native state');oldRaw+=len(aa)
                for q in cc.keys()-bb.keys():
                    p=cx*16+q[0],cz*16+q[2];realms=[realm for realm,v in new.items() if p in v];need(len(realms)==1,'V5 addition outside V2-authored column');materials[realms[0]][cc[q]['Name']]+=1;added+=1
        need(added==r['addedNewDryCells']==y['dry_blocks']-x['dry_blocks']==2111,'V5 added cell count differs');need(all(dict(v)==r['realms'][realm]['nativeMaterials'] for realm,v in materials.items()),'V5 per-realm actual native material census differs');need(x['source_water']==y['source_water']==228 and x['terrain_chunks']==y['terrain_chunks']==17859,'V5 native census differs')
        return {'V5AddedNewDryCells':added,'V5ActualMaterialCensus':{k:dict(v) for k,v in materials.items()},'V5OriginalRawStatesExact':oldRaw,'V5ChangedRegions':len(actual)}
def verify(old,base4,candidate,base3,base2,mask,signed,coverage,legacy,old_policy,sources):
    need((h(base4.read_bytes()),h(candidate.read_bytes()))==(V4,FULL),'wrong V4/V5 native archive inputs');saved_raw=v4.raw4;saved_full=v4.FULL
    def delta(original,v3,final,new):
        first=saved_raw(original,v3,base4,new);second=raw5(original,base4,final,new)
        return {'V4Transition':first,**second}
    try:
        v4.FULL=FULL;v4.raw4=delta;result=v4.verify(old,base3,candidate,base2,mask,signed,coverage,legacy,old_policy,sources)
    finally:v4.FULL=saved_full;v4.raw4=saved_raw
    result['base']=V4;result['gradedV3']=v4.V3
    return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','base4','candidate','base3','base2','mask','signed','coverage','legacy','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
