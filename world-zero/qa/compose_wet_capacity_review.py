"""Exact terrain refinement and capacity sibling plus independently reviewed wet region.
Review only, no automatic stage33 authority transfer or population repin."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_sanctuary_gathering_review import h,need,zip_item
BASE='3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0'
WET='cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e'
CAPACITY='4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d'
WET_REGION='region/r.-3.-1.mca'
CAPACITY_REGIONS={'region/r.-1.4.mca','region/r.-2.4.mca','region/r.-4.3.mca','region/r.-5.3.mca','region/r.4.-2.mca','region/r.4.0.mca'}
def compose(base,wet,capacity,out):
    need(tuple(h(x.read_bytes()) for x in (base,wet,capacity))==(BASE,WET,CAPACITY),'wrong exact siblings')
    with ZipFile(base) as b,ZipFile(wet) as a,ZipFile(capacity) as c:
        prior,w,m=(json.loads(z.read('geometry-receipt.json')) for z in (b,a,c))
        need(len(prior['regions'])==55 and prior['regions'].keys()==w['regions'].keys()==m['regions'].keys(),'wrong region roster')
        need({n for n in prior['regions'] if b.read(n)!=a.read(n)}=={WET_REGION},'wrong wet delta')
        need({n for n in prior['regions'] if b.read(n)!=c.read(n)}==CAPACITY_REGIONS and WET_REGION not in CAPACITY_REGIONS,'wrong dry refinement delta')
        m['regions'][WET_REGION]=w['regions'][WET_REGION];m['dry_blocks']-=5;m['source_water']=5
        need((m['terrain_chunks'],m['dry_blocks'])==(16856,48931764) and sum(r['dry_blocks'] for r in m['regions'].values())==m['dry_blocks'],'wrong exact native census')
        proof={'commonDryParent':BASE,'wetStageGeometry':WET,'capacityReview':CAPACITY,'wetRegion':WET_REGION,'dryRefinedRegions':sorted(CAPACITY_REGIONS),'unchangedParentRegions':48,'nativeChunks':16856,'dryBlocks':48931764,'sourceWater':5,'stage33AuthorityTransferred':False,'runtimeActivated':False,'visualApproval':False}
        for k in ('exactWetSourceComposition','wetMidComposition','wetLateComposition'):m['composition'][k]=w['composition'][k]
        m['composition']['wetCapacityComposition']=proof
        with ZipFile(out,'x') as z:
            for k,row in sorted(m['regions'].items()):
                v=a.read(k) if k==WET_REGION else c.read(k);need(h(v)==row['sha256'],'wrong native region digest');zip_item(z,k,v)
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF separate capacity and Embercrust geometry review with wet pocket; no Stage33 provider or native population transfer.\n')
    return {'archive':h(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','wet','capacity','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True))
