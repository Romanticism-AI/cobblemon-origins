"""Exact separate wet pocket and late terrain study, retaining mid and starter geometry."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json
from compose_sanctuary_gathering_review import h,need,zip_item
BASE='6b8338a06a30753c0ad74610ad7afe3e2839d79b03b6d24e013ec9bc77c69b44'
WET='e5058df14d43bfac22fe8a80359e12ae334547c23943db8b54af2d1c97027364'
LATE='3c8d901c3c45a84b3dc85eed9d75e48393153c425db2da2b8d1e697e6a7806c0'
WET_REGION='region/r.-3.-1.mca'
LATE_REGIONS={'region/r.-2.-5.mca','region/r.-2.4.mca','region/r.-3.-4.mca','region/r.0.4.mca','region/r.4.-2.mca'}
def compose(base,wet,late,out):
    need(tuple(h(x.read_bytes()) for x in (base,wet,late))==(BASE,WET,LATE),'wrong exact lineage')
    with ZipFile(base) as b,ZipFile(wet) as a,ZipFile(late) as c:
        old,w,m=(json.loads(z.read('geometry-receipt.json')) for z in (b,a,c))
        need(len(old['regions'])==55 and old['regions'].keys()==w['regions'].keys()==m['regions'].keys(),'wrong roster')
        need({n for n in old['regions'] if b.read(n)!=a.read(n)}=={WET_REGION},'wrong wet change')
        need({n for n in old['regions'] if b.read(n)!=c.read(n)}==LATE_REGIONS,'wrong late changes')
        need(WET_REGION not in LATE_REGIONS,'overlap')
        m['regions'][WET_REGION]=w['regions'][WET_REGION];m['dry_blocks']-=5;m['source_water']=5
        need(sum(x['dry_blocks'] for x in m['regions'].values())==m['dry_blocks']==48924502 and sum(x['chunks'] for x in m['regions'].values())==m['terrain_chunks']==16856,'wrong census')
        proof={'commonParent':BASE,'wetSource':WET,'lateSource':LATE,'wetRegion':WET_REGION,'lateRegions':sorted(LATE_REGIONS),'unchangedRegions':49,'nativeChunks':16856,'dryBlocks':48924502,'sourceWater':5,'runtimeActivated':False,'visualApproval':False}
        for k in ('exactWetSourceComposition','wetMidComposition'):m['composition'][k]=w['composition'][k]
        m['composition']['wetLateComposition']=proof
        with ZipFile(out,'x') as z:
            for k,r in sorted(m['regions'].items()):
                raw=a.read(k) if k==WET_REGION else c.read(k);need(h(raw)==r['sha256'],'region mismatch');zip_item(z,k,raw)
            zip_item(z,'geometry-receipt.json',json.dumps(m,sort_keys=True).encode()+b'\n');zip_item(z,'README.txt',b'OFF native region composition: wet pocket, starter, mid and late hunts. No registration or visual approval.\n')
    return {'archive':h(out.read_bytes()),**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','wet','late','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True))
