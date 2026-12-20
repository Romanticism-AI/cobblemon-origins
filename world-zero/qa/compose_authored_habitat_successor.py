"""Combine mutually independent dry landscape review branches. No save or install."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'continental'),str(ROOT/'platform')]
from rimefold_basin import zip_item
from galespine_lee_spall import records
from chunked_realm_route_graph import ChunkedGraph
from compare_landscape_routes import CENTRAL
from compose_realm_accesses import REFERENCE

BASE='a22a5e31abd3ba66beb77ebe8599490ccfb4de3c401cf4a65a57ecbb09891206'
GROVE='ffd32e79538ffe8f89fe2290d273163c55f7d4b7e583a5bf2fa9a7a834e1f467'
BRANCHES={
 'windfold':('cccf5db6bcefa5e34e84c0666e4577affeae45abfba460aefcb11f632371e3a4',
             ('region/r.4.-2.mca','region/r.4.-3.mca','region/r.5.-2.mca'),'grove'),
 'cinderwake':('37c9f154cfb1b89068d0d8f95743dbb23b6fecdbe5aa62457be13eb6c8d9c171',
              ('region/r.-1.4.mca','region/r.-2.4.mca'),'base'),
 'rimeglass':('dcc2ad04d20a5469435ea4e692f0c4dabe266127066f635f37e4afdc867676c4',
              ('region/r.-4.-5.mca',),'base')}
def sha(raw):return sha256(raw).hexdigest()
def need(ok,why):
    if not ok:raise ValueError(why)
def verify(path,pin):need(sha(path.read_bytes())==pin,'Unreviewed exact '+path.name)

def compose(base,grove,candidates,out):
    verify(base,BASE);verify(grove,GROVE)
    need(set(candidates)==set(BRANCHES),'Wrong independent branch set')
    with ZipFile(base) as b,ZipFile(grove) as g:
        meta=json.loads(b.read('geometry-receipt.json'))
        regions=meta['regions'];changed={};edits={}
        for key,(pin,names,ancestor) in BRANCHES.items():
            path=candidates[key];verify(path,pin)
            source=g if ancestor=='grove' else b
            with ZipFile(path) as z:
                rm=json.loads(z.read('geometry-receipt.json'))['regions']
                need(set(rm)==set(regions),'Region inventory differs')
                detected={n for n in regions if source.read(n)!=z.read(n)}
                need(detected==set(names),'Unexpected branch change: '+key)
                for n in names:
                    old=b.read(n);new=z.read(n)
                    need(n not in changed and source.read(n)==old,'Overlapping branch edits: '+n)
                    need(sha(new)==rm[n]['sha256'] and len(records(new))==rm[n]['chunks'],'Invalid branch manifest')
                    op,np=records(old),records(new)
                    need(op.keys()==np.keys(),'Native chunk inventory changed')
                    delta=rm[n]['dry_blocks']-regions[n]['dry_blocks']
                    edits[n]={'branch':key,'deltaVoxels':delta,
                              'changedPackets':sum(op[i]!=v for i,v in np.items()),
                              'oldRegion':sha(old),'newRegion':sha(new)}
                    regions[n]=rm[n];changed[n]=new
        meta['terrain_chunks']=sum(v['chunks'] for v in regions.values())
        meta['dry_blocks']=sum(v['dry_blocks'] for v in regions.values())
        meta['composition']={'parent':BASE,'branches':{k:v[0] for k,v in BRANCHES.items()},
                'nativeChanges':edits,'visualApproval':False,'runtimeVerified':False,'liquidWaterActivated':False}
        with ZipFile(out,'x') as z:
            for n in sorted(regions):zip_item(z,n,changed[n] if n in changed else b.read(n))
            zip_item(z,'geometry-receipt.json',json.dumps(meta,sort_keys=True).encode()+b'\n')
            zip_item(z,'README.txt',b'OFF dry authored terrain review. Not a playable save or install.\n')
    return {'archive':sha(out.read_bytes()),'regions':len(regions),'unchangedRegions':len(regions)-len(changed),
            'chunks':meta['terrain_chunks'],'dryBlocks':meta['dry_blocks'],'edits':edits,'visualApproval':False}

def routes(original,candidate,signed):
    verify(signed,REFERENCE)
    rows=json.loads(signed.read_bytes())['candidateWaypoints']
    graph=ChunkedGraph(original,candidate,sha(candidate.read_bytes()),allow_complex=True)
    distances=graph.distances(CENTRAL,{tuple(w['feet']) for w in rows})
    for realm in ('articuno','zapdos','moltres'):
        entries=[w for w in rows if w['realm']==realm]
        home=next(tuple(w['feet']) for w in entries if w['category']=='sanctuary')
        low=graph.distances(home,{tuple(w['feet']) for w in entries})
        for w in entries:
            pos=tuple(w['feet'])
            need(distances[pos]==w['steps_from_archive'] and low[pos]==w['steps_from_sanctuary'],'Signed distance drift: '+str(w.get('name',pos)))
    return {'signedDestinations':21,'preservedSignedDistances':42,'nativeClient':False}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('base','grove','windfold','cinderwake','rimeglass','out'):p.add_argument(k,type=Path)
    p.add_argument('--original',type=Path);p.add_argument('--signed',type=Path)
    a=p.parse_args();result=compose(a.base,a.grove,{k:getattr(a,k) for k in BRANCHES},a.out)
    if a.original and a.signed:result['routeProof']=routes(a.original,a.out,a.signed)
    print(json.dumps(result,indent=2,sort_keys=True))
