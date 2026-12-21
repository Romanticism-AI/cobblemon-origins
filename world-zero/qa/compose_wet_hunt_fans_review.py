"""Exact dry new acreage and earlier wet capacity geometry (disjoint raw regions).
Separate review; existing stage33 native proof and providers remain unchanged."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_sanctuary_gathering_review import h,need,zip_item
BASE='4518276a81a15d1e2618e22c081e871df8308c04a77d02eef5c419d86f4c819d'
WET='050782df22c3d157785c9c7565f1fea55e44c08cdedfcc57039760c89f26cb0a'
FANS='c5414de1da6ee1f592832a7eb12ab9644e2281ba3ce154ad669d86e8a363059a'
WET_REGION='region/r.-3.-1.mca';FAN_REGIONS={'region/r.-4.2.mca','region/r.4.0.mca'}
def compose(base,wet,fans,out):
    need(tuple(h(p.read_bytes()) for p in (base,wet,fans))==(BASE,WET,FANS),'wrong exact siblings')
    with ZipFile(base) as b,ZipFile(wet) as a,ZipFile(fans) as c:
        prior,w,m=(json.loads(z.read('geometry-receipt.json')) for z in (b,a,c))
        need(len(prior['regions'])==55 and prior['regions'].keys()==w['regions'].keys()==m['regions'].keys(),'wrong region roster')
        need({n for n in prior['regions'] if b.read(n)!=a.read(n)}=={WET_REGION},'wrong wet delta')
        need({n for n in prior['regions'] if b.read(n)!=c.read(n)}==FAN_REGIONS and WET_REGION not in FAN_REGIONS,'wrong fan delta')
        m['regions'][WET_REGION]=w['regions'][WET_REGION];m['dry_blocks']-=5;m['source_water']=5
        need((m['terrain_chunks'],m['dry_blocks'])==(16898,49075271) and sum(r['dry_blocks'] for r in m['regions'].values())==m['dry_blocks'],'wrong census')
        proof={'commonDryParent':BASE,'wetCapacitySource':WET,'dryNewFans':FANS,'wetRegion':WET_REGION,'dryFanRegions':sorted(FAN_REGIONS),'unchangedParentRegions':52,'nativeChunks':16898,'dryBlocks':49075271,'sourceWater':5,'stage33AuthorityTransferred':False,'nativeActivated':False,'visualApproval':False}
        for k in ('exactWetSourceComposition','wetMidComposition','wetLateComposition','wetCapacityComposition'):m['composition'][k]=w['composition'][k]
        m['composition']['wetHuntFansComposition']=proof
        with ZipFile(out,'x') as z:
            for k,row in sorted(m['regions'].items()):
                v=a.read(k) if k==WET_REGION else c.read(k);need(h(v)==row['sha256'],'wrong native region digest');zip_item(z,k,v)
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF distinct wet fan acreage review; no Stage33 authority or population cutover.\n')
    return {'archive':h(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','wet','fans','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True))
