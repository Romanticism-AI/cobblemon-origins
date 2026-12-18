"""Optional authored working embrasure on exact Slagveil, no movement or prior-column edits."""
from argparse import ArgumentParser
import json
from pathlib import Path
from zipfile import ZipFile
from cistern_split_spillway import encode
from slagveil_ravine import (SOURCE,HOST,REGION,read,digest,pinned,req,zip_item,first_hit,
    face_supported,walk,OLD_W,OLD_E)

BEFORE='6156819c23d83212155da9653a96649bf76ac8ed785b82f8297fbe9129daf34f'
BASE='23a68370f082c8b1739b2a4ea0e2b77330ab2b39d013e2c364194aac58fde49b'
# The blocked west face is opened between a two-block wind sill and a
# timber-free broken header: the two historic copper index voxels remain.
CUT=[*( (x,y,z) for x in (-692,-691) for y in (133,134,135) for z in (2219,2220) if z==2219 or x==-692),
     (-692,136,2220),(-691,133,2221),(-691,134,2221),(-691,135,2221),(-691,136,2221)]
SAW=[(-692,136,2219),(-691,136,2219)]
BENCH=[(-690,132,2219,'basalt'),(-689,132,2219,'basalt'),
       (-690,133,2219,'polished_andesite'),(-689,133,2219,'polished_andesite'),
       (-689,132,2220,'blackstone'),(-688,132,2220,'polished_tuff'),
       (-689,132,2221,'blackstone'),(-688,132,2221,'polished_andesite'),
       (-691,132,2221,'blackstone'),(-690,132,2222,'basalt'),
       (-690,131,2223,'polished_tuff'),(-689,131,2223,'polished_tuff'),
       (-690,133,2222,'basalt'),(-690,132,2221,'basalt'),(-690,133,2221,'basalt'),
       (-690,134,2221,'blackstone'),(-689,134,2221,'blackstone')]
# Signed approach looking through the cut to a ledge inside, not past a facade.
LOW=(-699,132,2229)
INNER=(-689,133,2219)

def build(parent,original,out):
    pinned(parent.read_bytes(),HOST);pinned(original.read_bytes(),BEFORE)
    with ZipFile(parent) as z: _,old=read(pinned(z.read(REGION),SOURCE))
    with ZipFile(original) as z:
        raw=pinned(z.read(REGION),BASE)
        p=json.loads(z.read('Slagveil-Ravine-Proof.json'))
    packets,b=read(raw);after=dict(b)
    oldcols={k[::2] for k in old};signed={tuple(q)[::2] for route in p['trails'] for q in route}
    cap={}
    for x,y,z in b:cap[x,z]=max(y,cap.get((x,z),-64))
    for q in CUT+SAW:
        req(b.get(q)=='polished_andesite','opaque original west face changed')
        after.pop(q)
    for x,y,z,m in BENCH:after[x,y,z]=m
    # Expose a small oblique, cool volcanic seam along the prospect's
    # existing east slip; recolor only exact real newly-authored orange caps.
    # Broken runs respect actual grades rather than facing the camera with
    # a flat painted board.
    seams=0
    for z,a,c,lo,hi in ((2204,-670,-650,144,153),(2205,-672,-649,143,154),
         (2206,-673,-650,141,153),(2207,-675,-650,139,152),(2208,-676,-655,138,150),
         (2209,-675,-660,136,149),(2210,-674,-664,136,148),(2211,-673,-667,135,146),
         (2212,-672,-669,136,143)):
        for x in range(a,c+1):
            q=x,cap[x,z],z
            if (x,z) not in signed and b[q]=='terracotta' and lo<=q[1]<=hi:
                after[q]='blackstone' if (z in (2205,2206) and q[1]>=144) else 'basalt'
                seams+=1
    removed=b.keys()-after.keys();added=after.keys()-b.keys()
    replaced={q for q in b.keys()&after.keys() if b[q]!=after[q]}
    changes=removed|added|replaced
    req(not ({q[::2] for q in changes}&(oldcols|signed)),'prior or signed column changed')
    req({q[::2] for q in b}=={q[::2] for q in after},'footprint changed')
    req(face_supported(after,set(added)),'floating additions')
    req(len(walk(after,OLD_W,OLD_E))==161,'old progression shortened')
    for witness in p['sightlines'].values():
        target=tuple(witness['target'])
        req(after.get(target)==witness['material'],'immutable witness material lost')
        req(first_hit(after,witness['eye'],tuple(q+.5 for q in target))==target,'immutable witness obstructed')
    eye=tuple(a+c for a,c in zip(LOW,(.5,1.62,.5)))
    aim=tuple(k+.5 for k in INNER)
    prev=first_hit(b,eye,aim);hit=first_hit(after,eye,aim)
    req(list(LOW) in p['trails'][2] and prev!=INNER and hit==INNER,f'working embrasure not visible from signed low eye {prev} {hit}')
    new_raw=encode(raw,packets,b,after,changes)
    reread,native=read(new_raw)
    req(native==after and set(reread)==set(packets),'native diff not exact')
    p['baselineConnectedDrySurfaceColumns']=p.pop('contiguousDrySurfaceColumns')
    p['baselineMasonryVoxels']=p.pop('masonryVoxels')
    p.pop('addedMaterials')
    p['nativeAddedBlocks']=len(native)-len(old)
    p.update({'schema':'origins/private-slagveil-open-bench/1','variantOf':BEFORE,'variantOfRegion':BASE,
         'candidateRegion':digest(new_raw),'voxelsAdded':len(added),'voxelsRemoved':len(removed),'voxelsReplaced':len(replaced),
         'priorOrSignedColumnsChanged':0,'strataCapsExposed':seams,'unchangedPackets':sum(v==reread[k] for k,v in packets.items()),
         'newSightline':{'feet':LOW,'eye':eye,'aim':aim,'originalFirstHit':prev,'alternateFirstHit':hit}})
    out.mkdir()
    with ZipFile(out/'Slagveil-Open-Bench-Private.zip','x') as z:
        zip_item(z,REGION,new_raw)
        zip_item(z,'Slagveil-Ravine-Proof.json',json.dumps(p,indent=2).encode()+b'\n')
    with ZipFile(out/'Slagveil-Open-Bench-Anvil-Audit.zip','x') as z:
        zip_item(z,REGION,new_raw)
        receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':len(reread),'dry_blocks':len(native),
                 'regions':{REGION:{'chunks':len(reread),'dry_blocks':len(native),'sha256':digest(new_raw)}}}
        zip_item(z,'geometry-receipt.json',json.dumps(receipt).encode())
        zip_item(z,'README.txt',b'Private art alternate only; no world metadata or runtime.')
    print(json.dumps({k:p[k] for k in ('candidateRegion','voxelsAdded','voxelsRemoved','voxelsReplaced',
         'priorOrSignedColumnsChanged','strataCapsExposed','unchangedPackets','newSightline')},indent=2))
if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for k in ('parent','original','out'):p.add_argument(k,type=Path)
    a=p.parse_args();build(a.parent,a.original,a.out)
