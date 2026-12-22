"""Independent V4 native raw and global dry graph proof, reusing exact V3 graph machinery."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json,sys
import verify_graded_corridor_entrances as v3
from verify_broad_corridor_landforms import h,need,raw_states,records
V3=v3.FULL
FULL='16b5ebc1c8595d6b26d3033f5e4f05e0c6e89483b237bf88ea016b8039f03889'
def raw4(old,parent,candidate,new):
    with ZipFile(old) as a,ZipFile(parent) as b,ZipFile(candidate) as c:
        x,y=(json.loads(z.read('geometry-receipt.json')) for z in (b,c));r=y['composition']['midCorridorEntranceMaterials'];carried=dict(y['composition']);carried.pop('midCorridorEntranceMaterials')
        need(carried==x['composition'] and x['regions'].keys()==y['regions'].keys(),'V4 lineage mismatch');actual={n for n in x['regions'] if b.read(n)!=c.read(n)};need(actual==r['regions'].keys(),'V4 unexpected changed regions')
        edited=set();removed=changed=oldRaw=0;plantsBefore=Counter();plantsAfter=Counter();flora={'minecraft:fern','minecraft:short_grass','minecraft:brown_mushroom'}
        claimed=set()
        for v in r['realms'].values():
            claimed.update((x,z) for x,_,z,_ in v['newFloorCuts']);claimed.update((x,z) for x,_,z,_ in v['topMaterialChanges']);claimed.update((x,z) for x,_,z,_,_ in v['relocatedNativeHerbs'])
        for n in sorted(actual):
            ap,bp,cp=(records(z.read(n)) for z in (a,b,c));need(bp.keys()==cp.keys(),'V4 packet roster altered');rx,rz=map(int,n[9:-4].split('.'));diff={i for i in bp if bp[i]!=cp[i]};need(diff==set(r['regions'][n]['changedPackets']),'V4 changed packet identity')
            for i in sorted(diff):
                cx,cz=rx*32+i%32,rz*32+i//32;aa=raw_states(ap[i]) if i in ap else {};bb,cc=raw_states(bp[i]),raw_states(cp[i]);need(cc.keys()<=bb.keys(),'V4 unexpectedly added a voxel');need(all(cc.get(q)==v for q,v in aa.items()),'V4 original raw state changed');oldRaw+=len(aa)
                # Raw states tuple (block id, canonical properties) names; independent normalized material census.
                for states,counter in ((bb,plantsBefore),(cc,plantsAfter)):
                    for state in states.values():
                        name=state['Name']
                        if name in flora:counter[name]+=1
                for q,state in bb.items():
                    if state==cc.get(q):continue
                    p=cx*16+q[0],cz*16+q[2];need(any(p in v for v in new.values()),'V4 edited non-V2-authored column');edited.add(p)
                    if q in cc:changed+=1
                    else:removed+=1
        need(edited==claimed,'V4 actual changed column witness differs');need(removed==r['netRemovedNewDryCells']==x['dry_blocks']-y['dry_blocks']==186,'V4 removed count differs');need(plantsBefore==plantsAfter and sum(plantsBefore.values())>=24,'V4 native herb conservation differs');need(x['source_water']==y['source_water']==228 and x['terrain_chunks']==y['terrain_chunks']==17859,'V4 native census')
        return {'actualV4EditedColumns':len(edited),'V4RemovedNewDryCells':removed,'V4RawMaterialChanges':changed,'V4OldOriginalRawStatesInChangedPacketsExact':oldRaw,'V4ChangedRegions':len(actual),'V4NativeHerbCensusUnchanged':dict(plantsAfter)}
def verify(old,base3,candidate,base2,mask,signed,coverage,legacy,old_policy,sources):
    need((h(base3.read_bytes()),h(candidate.read_bytes()))==(V3,FULL),'wrong V3/V4 inputs')
    old_raw=v3.raw_delta;previous_full=v3.FULL
    # Reuse exact V3 all-world reachability proof with independently
    # pinned V4 reader and two independently verified raw transitions.
    # V3 historical native and route tests are not relabeled V4.
    def delta(original,v2,final,new):
        first=old_raw(original,v2,base3,new);second=raw4(original,base3,final,new)
        return {'V3Transition':first,**second}
    try:
        v3.FULL=FULL;v3.raw_delta=delta
        result=v3.verify(old,base2,candidate,mask,signed,coverage,legacy,old_policy,sources)
    finally:v3.FULL=previous_full;v3.raw_delta=old_raw
    result['base']=V3;result['broadV2']=v3.V2
    return result
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('old','base3','candidate','base2','mask','signed','coverage','legacy','old_policy'):p.add_argument(k,type=Path)
    p.add_argument('sources',type=Path,nargs=7);print(json.dumps(verify(**vars(p.parse_args())),sort_keys=True,indent=2))
