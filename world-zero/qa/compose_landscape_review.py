"""Combine exact reviewed-but-unmounted landscape drafts into one offline codec archive."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json,re,sys,zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'continental'),str(ROOT/'platform')]
from galespine_lee_spall import records,payload,chunk_key
from offline_anvil import chunk_nbt,parse_chunk,SECTOR
from moraine_approach import unpack
from build_exploration_save import zip_item

BASE='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
PINS={
    'rimecross':('a2b91c7e736ee4521632b46c70fdad4df86e7f9cdc89a0bcb73d5c68350fb119',{'region/r.-4.-2.mca'}),
    'lower_saddle':('be2e1afda7ea92fe03c936758065af71d9e632ec761d4f76ecfb7c46b094620d',{'region/r.-2.-1.mca'}),
    'fulgar':('2db4b023eda85ff7d6b4a63f2406f5fa9afe5902dd9e9beab410891733a0f3f9',{'region/r.3.1.mca','region/r.4.1.mca'}),
}
WINDOW=(-1670,-1505,685,831)
ASH_BEFORE='43521fc0b2a3cf18ac45e5d27d380310e48da53f908dc2efef1743529bb5e445'
ASH_AFTER='a06cf63aa8823d68bb30297e621803f93385f3578f65685033167adf6027e26e'
REGION=re.compile(r'region/r\.(-?\d+)\.(-?\d+)\.mca\Z')
def h(raw):return sha256(raw).hexdigest()
def need(ok,msg):
    if not ok:raise ValueError(msg)

def decoded(raw,rx,rz,plants=False):
    packets=records(raw);vox={}
    for i,p in packets.items():
        cx=rx*32+i%32;cz=rz*32+i//32
        for (x,y,z),m in parse_chunk(payload(p),cx,cz,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=plants).items():
            vox[cx*16+x,y,cz*16+z]=m.removeprefix('minecraft:')
    return packets,vox

def rewrite_ash(raw,rx,rz,before,after):
    packets,old=decoded(raw,rx,rz)
    inside=lambda p: WINDOW[0]<=p[0]<=WINDOW[1] and WINDOW[2]<=p[2]<=WINDOW[3]
    old_window={p:v for p,v in old.items() if inside(p)}
    expected={p:v for p,v in before.items() if p[0]//512==rx and p[2]//512==rz}
    need(old_window==expected,'before window does not match full canonical region')
    target={p:v for p,v in after.items() if p[0]//512==rx and p[2]//512==rz}
    need(all(inside(p) for p in target),'after window escapes reviewed bounds')
    changed={p for p in old_window.keys()|target.keys() if old_window.get(p)!=target.get(p)}
    if not changed:
        return raw,dict(oldWindowCells=len(old_window),newWindowCells=len(target),changedVoxelPositions=0,newColumns=0,unchangedOutsideWindow=True)
    by=defaultdict(set)
    for x,y,z in changed:by[x//16,z//16].add((x,y,z))
    updated=dict(packets)
    for (cx,cz),positions in by.items():
        i=chunk_key(cx,cz)
        prior=parse_chunk(payload(packets[i]),cx,cz) if i in packets else {}
        if i in packets:need(chunk_nbt(cx,cz,prior)==payload(packets[i]),'old chunk metadata not supported')
        current=dict(prior)
        for x,y,z in positions:
            local=x%16,y,z%16
            wanted=target.get((x,y,z))
            if wanted is None:current.pop(local,None)
            else:current[local]='minecraft:'+wanted
        if not current:updated.pop(i,None)
        else:
            data=zlib.compress(chunk_nbt(cx,cz,current),9)
            blob=(len(data)+1).to_bytes(4,'big')+b'\x02'+data
            updated[i]=blob+bytes((-len(blob))%SECTOR)
    head=bytearray(SECTOR);sector=2;stream=[]
    for i,p in sorted(updated.items()):
        n=len(p)//SECTOR;need(n<256,'oversized region packet')
        head[i*4:i*4+4]=sector.to_bytes(3,'big')+bytes([n]);stream.append(p);sector+=n
    encoded=bytes(head)+raw[SECTOR:2*SECTOR]+b''.join(stream)
    _,readback=decoded(encoded,rx,rz)
    need(readback==({p:m for p,m in old.items() if not inside(p)}|target),'full region comparison failed')
    need(all(updated[i]==p for i,p in packets.items() if i not in {chunk_key(cx,cz) for cx,cz in by}),'untouched packets changed')
    return encoded,dict(oldWindowCells=len(old_window),newWindowCells=len(target),changedVoxelPositions=len(changed),newColumns=len({p[::2] for p in target}-{p[::2] for p in old_window}),unchangedOutsideWindow=True)

def compose(base,rimecross,lower_saddle,fulgar,ash_before,ash_after,out):
    need(h(base.read_bytes())==BASE,'exact standard base required')
    candidates={}
    for name,archive in (('rimecross',rimecross),('lower_saddle',lower_saddle),('fulgar',fulgar)):
        pin,keys=PINS[name]
        need(h(archive.read_bytes())==pin,'unreviewed '+name)
        with ZipFile(archive) as z:
            names=[n for n in z.namelist() if REGION.fullmatch(n)]
            need(set(names)==keys and len(names)==len(keys) and not keys&candidates.keys(),'unexpected or overlapping region draft')
            for n in names:candidates[n]=(name,z.read(n))
    b,a=ash_before.read_bytes(),ash_after.read_bytes()
    need(h(b)==ASH_BEFORE and h(a)==ASH_AFTER,'unreviewed Ashford window')
    before,after=unpack(json.loads(b)),unpack(json.loads(a))
    ash_keys={'region/r.-4.1.mca','region/r.-3.1.mca'}
    need(not ash_keys&candidates.keys(),'Ashford overlap')
    notes={};unchanged_touches=[]
    with ZipFile(base) as source:
        regions={n:source.read(n) for n in source.namelist() if REGION.fullmatch(n)}
    need(len(regions)==42 and set(candidates)|ash_keys<=regions.keys(),'unexpected full region set')
    with ZipFile(out,'x') as target:
        receipt={};total=0;chunks=0
        for n,original in sorted(regions.items()):
            rx,rz=map(int,REGION.fullmatch(n).groups())
            variant=original
            if n in candidates:
                name,variant=candidates[n]
                _,old=decoded(original,rx,rz)
                _,new=decoded(variant,rx,rz,plants=name=='fulgar')
                need(all(new.get(p)==v for p,v in old.items()),'additive landscape modified a protected old voxel')
                notes[n]={'candidate':name,'addedVoxelCount':len(new)-len(old),'newColumns':len({p[::2] for p in new}-{p[::2] for p in old}),'oldVoxelsChanged':0}
            elif n in ash_keys:
                variant,notes[n]=rewrite_ash(original,rx,rz,before,after)
                notes[n]['candidate']='ashford-local-window'
            if n in notes and variant==original:
                unchanged_touches.append(n);del notes[n]
            plants=n in candidates and candidates[n][0]=='fulgar'
            p,v=decoded(variant,rx,rz,plants=plants)
            chunks+=len(p);total+=len(v)
            receipt[n]={'sha256':h(variant),'chunks':len(p),'dry_blocks':len(v)}
            zip_item(target,n,variant)
        doc={'schema':'origins.world-zero.offline-anvil-receipt.v1','terrain_chunks':chunks,'dry_blocks':total,'regions':receipt,
             'composition':{'baseline':BASE,'changedRegions':notes,'unchangedRegions':len(regions)-len(notes),'unchangedCandidateTouches':unchanged_touches,
                            'notAPlayableSave':True,'runtimePacks':False,'waterActivated':False,'visualApproval':False}}
        zip_item(target,'geometry-receipt.json',json.dumps(doc,sort_keys=True).encode())
        zip_item(target,'README.txt',b'Geometry comparison only. Unmounted visual candidates, no active gameplay or server metadata.')
    return doc['composition']|{'sha256':h(out.read_bytes()),'nativeChunks':chunks,'dryBlocks':total}

if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('base','rimecross','lower-saddle','fulgar','ash-before','ash-after','out'):p.add_argument('--'+n,type=Path,required=True)
    print(json.dumps(compose(**vars(p.parse_args())),indent=2))
