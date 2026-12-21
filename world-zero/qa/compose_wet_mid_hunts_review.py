"""Disjoint native-region composition: dry midland habitat plus signed wet source."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_sanctuary_gathering_review import h,need,zip_item
BASE='ac0923d79a4c1f5af1019da5c9eaa17c25b360495bae960803ae9f9122048787'
WET='ff1045fb959a24defacbd2a8f0eecdb484b4aef0d8f0f9dc5e8ac326edb124a4'
MID='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
WET_REGION='region/r.-3.-1.mca'
MID_REGIONS={'region/r.-4.-4.mca','region/r.-4.-3.mca','region/r.3.1.mca','region/r.-4.3.mca'}
def compose(base,wet,mid,out):
    need(tuple(h(x.read_bytes()) for x in (base,wet,mid))==(BASE,WET,MID),'wrong exact lineage')
    with ZipFile(base) as b,ZipFile(wet) as a,ZipFile(mid) as c:
        old,w,m=(json.loads(z.read('geometry-receipt.json')) for z in (b,a,c))
        need(len(old['regions'])==55 and old['regions'].keys()==w['regions'].keys()==m['regions'].keys(),'wrong roster')
        need({n for n in old['regions'] if b.read(n)!=a.read(n)}=={WET_REGION},'wrong wet change')
        need({n for n in old['regions'] if b.read(n)!=c.read(n)}==MID_REGIONS,'wrong mid changes')
        need(WET_REGION not in MID_REGIONS,'overlap')
        m['regions'][WET_REGION]=w['regions'][WET_REGION];m['dry_blocks']-=5;m['source_water']=5
        need(sum(x['dry_blocks'] for x in m['regions'].values())==m['dry_blocks']==48924502 and sum(x['chunks'] for x in m['regions'].values())==m['terrain_chunks']==16856,'wrong census')
        proof={'commonParent':BASE,'wetSource':WET,'midSource':MID,'wetRegion':WET_REGION,'midRegions':sorted(MID_REGIONS),'unchangedRegions':50,'nativeChunks':16856,'dryBlocks':48924502,'sourceWater':5,'runtimeActivated':False,'visualApproval':False}
        m['composition']['exactWetSourceComposition']=w['composition']['exactWetSourceComposition'];m['composition']['wetMidComposition']=proof
        with ZipFile(out,'x') as z:
            for k,r in sorted(m['regions'].items()):
                raw=a.read(k) if k==WET_REGION else c.read(k);need(h(raw)==r['sha256'],'region mismatch');zip_item(z,k,raw)
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF native region composition, wet pocket and mid hunts. No registration or visual approval.\n')
    return {'archive':h(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','wet','mid','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True))
