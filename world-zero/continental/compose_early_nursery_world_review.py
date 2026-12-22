"""Exact three-way independent native region/packet composition, no auto-repin."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p) for p in ('','continental','qa','platform','zapdos','moltres','wildlife/renewable_population','articuno')]
from mid_corridor_landform_infill import h,need,records,rebuild,zip_item
ANCESTOR='e56e586c893360f3008653ddf42cd964f43aefd5d36e1dd6b3c5fc35c674388e'
NURSERY='564377487920d0320d994324ef255a5154a72afce8f6817ee5972a9bd99d4d26'
WORLD='723e9b1b9cd8981648bf96be22c3784fb0a1f083b83a43361fa53929ac586a3a'
CHANGED={'region/r.-2.1.mca':(169,170,199,201),'region/r.-3.-1.mca':(17,18,48,49,80,81),'region/r.1.0.mca':(651,683,684,716,748)}
def compose(ancestor,nursery,world,out):
    need(tuple(h(p.read_bytes()) for p in (ancestor,nursery,world))==(ANCESTOR,NURSERY,WORLD),'wrong exact merge inputs')
    with ZipFile(ancestor) as a,ZipFile(nursery) as b,ZipFile(world) as c:
        x,y,z=(json.loads(v.read('geometry-receipt.json')) for v in (a,b,c));rows=z['regions'];need(x['regions'].keys()==y['regions'].keys() and x['regions'].keys()<=z['regions'].keys(),'source region roster mismatch');need({n for n in x['regions'] if a.read(n)!=b.read(n)}==set(CHANGED),'unexpected nursery region')
        need(y['dry_blocks']-x['dry_blocks']==26 and y['terrain_chunks']==x['terrain_chunks'] and y['source_water']==x['source_water']==113,'nursery source dry/water counts mismatch')
        nurseryKeys=set(y['composition'])-set(x['composition']);need(nurseryKeys=={'captureNurseryGroundworks','captureNurseryCombinedReview'} and all(y['composition'][k]==v for k,v in x['composition'].items()),'nursery changed prior composition')
        need(all(z['composition'][k]==v for k,v in x['composition'].items()),'world changed prior composition');need(not(nurseryKeys&z['composition'].keys()),'nursery authority already present')
        revised={};proof={};total=0
        for n,expected in sorted(CHANGED.items()):
            aa,bb,cc=(arc.read(n) for arc in (a,b,c));ap,bp,cp=map(records,(aa,bb,cc));need(ap.keys()==bp.keys() and ap.keys()<=cp.keys(),'packet roster mismatch')
            dn={i for i in bp if bp[i]!=ap[i]};dw={i for i in cp if cp[i]!=ap.get(i)};need(dn==set(expected) and not(dn&dw),'actual changed native packet overlap; cell review needed')
            need(aa[4096:8192]==bb[4096:8192]==cc[4096:8192],'native timestamp headers differ')
            result=dict(cp);result.update({i:bp[i] for i in dn});v=rebuild(cc,result);need(records(v)==result,'merged region packet table mismatch');need(all(result[i]==p for i,p in cp.items() if i not in dn),'world packet lost');need(all(result[i]==bp[i] for i in dn),'nursery packet lost');need(not dw or v!=bb,'blind nursery region replacement')
            extra=y['regions'][n]['dry_blocks']-x['regions'][n]['dry_blocks'];total+=extra;rows[n].update(sha256=h(v),dry_blocks=rows[n]['dry_blocks']+extra);revised[n]=v
            proof[n]={'ancestorRegionSha256':h(aa),'nurseryRegionSha256':h(bb),'worldRegionSha256':h(cc),'mergedRegionSha256':h(v),'nurseryChangedPackets':sorted(dn),'worldChangedPackets':sorted(dw),'overlappingChangedPackets':[], 'dryAdditions':extra}
        need(total==26,'merged nursery dry delta differs');z['dry_blocks']+=total
        for k in nurseryKeys:z['composition'][k]=y['composition'][k]
        r={'schema':'origins/early-corridor-nursery-composition/1','sharedRimewoodAncestor':ANCESTOR,'nurseryReview':NURSERY,'earlyWorldReview':WORLD,'regions':proof,'nativePacketOverlap':0,'nurseryDryAdditions':26,'unrelatedWorldRegionsByteExact':len(rows)-len(revised),'nativeApricornBlocksPlaced':0,'resourceCreditAuthorized':False,'runtimeActivated':False,'stage33AuthorityRepinned':False,'visualApproval':False}
        z['composition']['earlyCorridorNurseryComposition']=r
        with ZipFile(out,'x') as dest:
            for n,row in sorted(rows.items()):
                v=revised.get(n)
                if v is None:v=c.read(n)
                need(h(v)==row['sha256'],'merged native region digest differs');zip_item(dest,n,v)
            zip_item(dest,'geometry-receipt.json',json.dumps(z,sort_keys=True).encode()+b'\n');zip_item(dest,'README.txt',b'OFF exact early+mid world and nursery groundworks; no native Apricorn crop, credit or activation.\n')
    return {'archive':h(out.read_bytes()),'nativeChunks':z['terrain_chunks'],'dryBlocks':z['dry_blocks'],'waterSources':z['source_water'],**r}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('ancestor','nursery','world','out'):p.add_argument(k,type=Path)
    print(json.dumps(compose(**vars(p.parse_args())),sort_keys=True,indent=2))
