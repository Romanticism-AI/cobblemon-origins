"""Exact dry sorting arch and earlier wet hunt fans geometry (disjoint raw regions).
Separate review; existing stage33 native proof and providers remain unchanged."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_sanctuary_gathering_review import h,need,zip_item
BASE='c5414de1da6ee1f592832a7eb12ab9644e2281ba3ce154ad669d86e8a363059a'
WET='68cd2e4596de86fe3f2771a898f971aa4be11f64450424f68a9cbb364b4b636a'
FANS='fb52b37d5b21b121152659f6c3cf43ba709c641b93fd59542c7dbb0523245c61'
WET_REGION='region/r.-3.-1.mca';FAN_REGIONS={'region/r.-4.2.mca'}
def compose(base,wet,fans,out):
    need(tuple(h(p.read_bytes()) for p in (base,wet,fans))==(BASE,WET,FANS),'wrong exact siblings')
    with ZipFile(base) as b,ZipFile(wet) as a,ZipFile(fans) as c:
        prior,w,m=(json.loads(z.read('geometry-receipt.json')) for z in (b,a,c))
        need(len(prior['regions'])==55 and prior['regions'].keys()==w['regions'].keys()==m['regions'].keys(),'wrong region roster')
        need({n for n in prior['regions'] if b.read(n)!=a.read(n)}=={WET_REGION},'wrong wet delta')
        need({n for n in prior['regions'] if b.read(n)!=c.read(n)}==FAN_REGIONS and WET_REGION not in FAN_REGIONS,'wrong fan delta')
        m['regions'][WET_REGION]=w['regions'][WET_REGION];m['dry_blocks']-=5;m['source_water']=5
        need((m['terrain_chunks'],m['dry_blocks'])==(16898,49075651) and sum(r['dry_blocks'] for r in m['regions'].values())==m['dry_blocks'],'wrong census')
        proof={'commonDryParent':BASE,'wetFansSource':WET,'drySortingArch':FANS,'wetRegion':WET_REGION,'dryArchRegions':sorted(FAN_REGIONS),'unchangedParentRegions':53,'nativeChunks':16898,'dryBlocks':49075651,'sourceWater':5,'stage33AuthorityTransferred':False,'nativeActivated':False,'visualApproval':False}
        for k in ('exactWetSourceComposition','wetMidComposition','wetLateComposition','wetCapacityComposition','wetHuntFansComposition'):m['composition'][k]=w['composition'][k]
        m['composition']['wetSortingArchComposition']=proof
        with ZipFile(out,'x') as z:
            for k,row in sorted(m['regions'].items()):
                v=a.read(k) if k==WET_REGION else c.read(k);need(h(v)==row['sha256'],'wrong native region digest');zip_item(z,k,v)
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF distinct wet sorting arch review; no Stage33 authority or population cutover.\n')
    return {'archive':h(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','wet','fans','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True))
