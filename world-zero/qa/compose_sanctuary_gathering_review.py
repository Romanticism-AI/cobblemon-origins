"""Exact raw-chunk composition of separately reviewed sanctuary and resource siblings.

The old canonical host predicates intentionally differ at nine physical nodes.
No dynamic placement, pack authority migration, visual approval or installation.
"""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json,sys
from compose_dungeon_identity_review import zip_item,need
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/'continental'),str(WORLD/'platform')]
from galespine_lee_spall import records,SECTOR
PARENT='31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9'
LANDMARK='4f14249ad37f16290b6871271f674c1b8540bbedb966e59f3a50ce34d43c18b8'
ACREAGE='056d809995c00fcaee8ac32b305ee009255639e3af69a48b84d49e502faa57af'
ACREAGE_EXPECTED='c2cf4ef840e5237a5b2b1c259c78d7635363b51a285a9329c5924042c03203dc'
GATHER='9d39fbb442129ec0829861d006e0329a11ac340e0e317cf54637848ee925569a'
EXPECTED='af8a87736df44a756bb6a442cc823286ef8d506f2b7052b1b255c4141bc3f044'
SANC_REGIONS={'region/r.-2.1.mca','region/r.-3.-1.mca','region/r.1.0.mca'}
GATHER_REGIONS={'region/r.-2.1.mca','region/r.-3.1.mca','region/r.1.1.mca'}
OVERLAP='region/r.-2.1.mca'
def h(raw):return sha256(raw).hexdigest()
def merge(base,x,y):
    b,a,c=map(records,(base,x,y))
    need(b.keys()<=a.keys() and b.keys()<=c.keys(),'old native packet removed')
    da={k for k in b.keys()|a.keys() if b.get(k)!=a.get(k)}
    dc={k for k in b.keys()|c.keys() if b.get(k)!=c.get(k)}
    need(not da&dc,'overlapping changed native packet, do not merge')
    need(base[SECTOR:2*SECTOR]==x[SECTOR:2*SECTOR]==y[SECTOR:2*SECTOR],'timestamp table differs')
    packets={**b,**{k:a[k] for k in da},**{k:c[k] for k in dc}}
    header=bytearray(SECTOR);sector=2;parts=[]
    for k,packet in sorted(packets.items()):
        n=len(packet)//SECTOR;need(0<n<256 and len(packet)==n*SECTOR,'invalid packet length')
        header[k*4:k*4+4]=sector.to_bytes(3,'big')+bytes([n]);parts.append(packet);sector+=n
    result=bytes(header)+base[SECTOR:2*SECTOR]+b''.join(parts)
    need(records(result)==packets,'combined packet bytes differ')
    return result,{'landmarkChangedPackets':sorted(da),'resourceChangedPackets':sorted(dc),'overlap':[],'unchangedPackets':len(set(b)-da-dc)}
def compose(parent,landmarks,gather,out,acreage=False):
    source=ACREAGE if acreage else LANDMARK
    need(tuple(h(x.read_bytes()) for x in (parent,landmarks,gather))==(PARENT,source,GATHER),'exact three geometry archives required')
    with ZipFile(parent) as b,ZipFile(landmarks) as a,ZipFile(gather) as c:
        meta,sa,ga=(json.loads(z.read('geometry-receipt.json')) for z in (b,a,c))
        old=meta['regions'];src=sa['regions'];res=ga['regions'];need(len(old)==55 and old.keys()==src.keys()==res.keys(),'wrong exact region roster')
        need({k for k in old if b.read(k)!=a.read(k)}==SANC_REGIONS and {k for k in old if b.read(k)!=c.read(k)}==GATHER_REGIONS,'unexpected changed regions')
        combined={};review={}
        for k in old:
            if k==OVERLAP:
                raw,review=merge(b.read(k),a.read(k),c.read(k))
                need(len(review['landmarkChangedPackets'])==(25 if acreage else 10) and len(review['resourceChangedPackets'])==1,'unexpected packet sets')
                row={'sha256':h(raw),'chunks':src[k]['chunks']+res[k]['chunks']-old[k]['chunks'],
                     'dry_blocks':src[k]['dry_blocks']+res[k]['dry_blocks']-old[k]['dry_blocks']}
                need(len(records(raw))==row['chunks'],'merged packet count differs')
            elif k in SANC_REGIONS:raw=a.read(k);row=src[k]
            elif k in GATHER_REGIONS:raw=c.read(k);row=res[k]
            else:raw=b.read(k);row=old[k]
            need(h(raw)==row['sha256'],'native region hash mismatch');combined[k]=(raw,row)
        proof={'commonParent':PARENT,'sanctuarySource':source,'physicalResourceSource':GATHER,'exactChangedRegions':sorted(SANC_REGIONS|GATHER_REGIONS),
               'unchangedRegions':50,'sharedRegion':OVERLAP,'sharedRegionPacketProof':review,
               'intentionalPhysicalResourceHostDifferences':9,'oldCanonicalPredicateChangesExpected':36,'nativeRuntimeVerified':False,'visualApproval':False}
        meta['regions']={k:v[1] for k,v in combined.items()};meta['terrain_chunks']=sum(r['chunks'] for r in meta['regions'].values())
        meta['dry_blocks']=sum(r['dry_blocks'] for r in meta['regions'].values())
        need((meta['terrain_chunks'],meta['dry_blocks'])==((16799,48723778) if acreage else (16757,48624434)),'combined geometry census')
        meta['composition']={'sanctuaryPriorComposition':sa['composition'],'gatheringPriorComposition':ga['composition'],'exactDisjointPacketReview':proof}
        with ZipFile(out,'x') as z:
            for k,(raw,_) in sorted(combined.items()):zip_item(z,k,raw)
            zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF exact sanctuary/gathering raw packet composition review. Nine physical host changes require independent corrected runtime. Visual HOLD, no install.\n')
    chosen=ACREAGE_EXPECTED if acreage else EXPECTED
    need(h(out.read_bytes())==chosen,'exact combined archive not reproduced')
    return {'archive':h(out.read_bytes()),'nativeChunks':meta['terrain_chunks'],'nativeBlocks':meta['dry_blocks'],**proof}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','landmarks','gather','out'):p.add_argument(k,type=Path)
    p.add_argument('--acreage',action='store_true')
    print(json.dumps(compose(**vars(p.parse_args())),indent=2))
