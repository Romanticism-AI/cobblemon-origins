"""Continuous dry bank where Stormlee's established starter trail loses its west slope."""
from argparse import ArgumentParser
import json
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/n) for n in ('moltres','continental','platform','qa')]
from dove_gully_native_join import (need,pin,digest,records,payload,parse_chunk,chunk_nbt,
                     native_packet,compose_packets,chunk_key,stance_graph,walk,reconstruct,zip_item,audit)
from dove_gully_west_bank import tops,trace,connected_columns
from moraine_seam import cross
from reedglass_approach import APPROACH
from sparse_world import bounded_read,strict,parse_masks

HOST='7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f'
MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
REGION='region/r.1.0.mca'
PAD=(672,79,290)
LIMITS=(353,411)

def scene(packets):
    result={}
    for i,p in packets.items():
        cx,cz=32+i%32,i//32
        if not (39<=cx<=49 and 17<=cz<=28):
            continue
        result.update({(cx*16+x,y,cz*16+z):m.removeprefix('minecraft:')
                       for (x,y,z),m in parse_chunk(payload(p),cx,cz).items()})
    return result


def seam(b):
    s=tops(b)
    trail={z:x for (x,z),_ in cross(APPROACH[:5]).items()}
    rows={}
    for z in range(LIMITS[0]-2,LIMITS[1]+3):
        x=trail[z]
        need((x,z) in s,'native trail disappeared before slope')
        while (x-1,z) in s:
            x-=1
        rows[z]=(x,s[x,z])
    return s,rows


def terrain(b,mask):
    surface,rim=seam(b)
    ext={}
    for z in range(*LIMITS):
        x,grade=rim[z]
        side=[rim[k][1] for k in range(z-2,z+3)]
        typical=sorted(side)[2]
        # An alluvial/colluvial toe tapers on both sides, with no raised deck.
        wave=math.sin(math.pi*(z-LIMITS[0]+1)/(LIMITS[1]-LIMITS[0]+1))
        bulk=round((24+4*math.sin((z-364)/12))*wave**.72)
        for d in range(1,bulk+1):
            u=x-d
            if (u,z) in surface:
                break
            cx,dx=divmod(u,16); cz,dz=divmod(z,16)
            rows=mask.get((cx,cz))
            if rows is None or not rows[dz] & (1<<dx):
                break
            # Bank falls away from the signed path, interrupted by oblique
            # tuff and clay seams. There is no new skybridge or floor tray.
            toe=max(1,bulk)
            h=round((grade*.45+typical*.55)-1-.28*d-
                    2.8*math.sin(math.pi*d/(toe+3))+
                    1.1*math.sin((z+2*u)/13)*min(1,d/5))
            for y in range(h-7,h+1):
                band=(y+int(z*.11)+int(u*.055))%13
                material='stone' if y<h-4 else 'tuff' if band not in (0,1,12) else 'basalt'
                if y==h and 5<d<toe-2 and band in (6,7,8):
                    material='clay'
                ext[u,y,z]=material
    cols={p[::2] for p in ext}
    need(500<=len(cols)<=1800 and connected_columns(cols),'not a continuous bounded landform')
    need(not cols & surface.keys(),'bank overwrites prior ground')
    return ext,rim


def witness(before,ext,rim):
    after=before|ext
    old,new=stance_graph(before),stance_graph(after)
    path=list((x,y,z) for (x,z),y in cross(APPROACH[:5]).items())
    checks=[PAD,*[path[i] for i in (0,12,29,47,68,86,110)]]
    _,from_home=walk(before,old,PAD)
    for a in checks:
        _,u=walk(before,old,a)
        _,v=walk(after,new,a)
        need(all(q in u and u[q]==v.get(q) for q in checks),'known starter distances changed')
    need(all(p[1] in old.get(p[::2],()) and p[1] in new.get(p[::2],()) for p in path),
         'old signed first route or headroom changed')
    _,reachable=walk(after,new,PAD)
    added={p[::2] for p in ext}
    reached=len({p[::2] for p in reachable if p[::2] in added})
    need(reached>=500,'the new slope is visually speculative but physically disconnected')
    rays=[]
    bs=tops(before); ans=tops(after)
    for z in (365,374,386,396):
        x,h=rim[z]; p=(x,h+1,z)
        need(p in from_home,'chosen exact west-rim eye was not reachable from Stormlee')
        eye=(x+.5,h+2.62,z+.5)
        for pitch in (-20,-28,-36):
            b,bd,bg=trace(before,bs,eye,math.pi,math.radians(pitch),60)
            a,ad,ag=trace(after,ans,eye,math.pi,math.radians(pitch),60)
            rays.append({'feet':p,'stormleeDrySteps':from_home[p],'pitch':pitch,'before':b,'after':a,'beforeEmpty':bg,'afterEmpty':ag})
    hits=sum(row['after'] in ext and not row['afterEmpty'] for row in rays)
    need(hits>=8,'new slope not seen from real old path-side stances')
    return {'oldRouteStances':len(path),'identicalDistanceComparisons':len(checks)**2,
            'newReachableColumns':reached,'candidateForegroundRayHits':hits,'views':rays,'newDryBlocks':len(ext),'newColumns':len(added)}


def build(source,mask,out,jar,java):
    need(not out.exists() and not out.is_symlink(),'choose new output')
    pin(source,HOST)
    raw=bounded_read(mask)
    need(digest(raw)==MASK,'unexpected territorial reservation')
    masks=parse_masks(strict(raw))
    with ZipFile(source) as z:
        original=z.read('ORIGINS-Private-Rehearsal/'+REGION)
    old=records(original)
    before=scene(old)
    ext,rim=terrain(before,masks['zapdos'])
    proof=witness(before,ext,rim)
    chunks={}
    for (x,y,z),m in ext.items():
        cx,cz=x//16,z//16
        need((cx//32,cz//32)==(1,0),'outside exact Zapdos region')
        chunks.setdefault((cx,cz),{})[x%16,y,z%16]='minecraft:'+m
    revised=dict(old)
    for (cx,cz),delta in chunks.items():
        key=chunk_key(cx,cz)
        src=payload(old[key]) if key in old else None
        prior=parse_chunk(src,cx,cz) if src else {}
        need(src is None or chunk_nbt(cx,cz,prior)==src,'existing native metadata drift')
        need(not prior.keys()&delta.keys(),'existing native voxels overwritten')
        revised[key]=native_packet(chunk_nbt(cx,cz,prior|delta))
    native=compose_packets(original,revised)
    r=records(native)
    need(r==revised and native[4096:8192]==original[4096:8192] and
         scene(r)==before|ext,'unexpected region rewrite')
    total=sum(len(parse_chunk(payload(v),32+i%32,i//32)) for i,v in r.items())
    meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':
          {REGION:{'sha256':digest(native),'chunks':len(r),'dry_blocks':total}},
          'terrain_chunks':len(r),'dry_blocks':total}
    proof.update(schema='origins/stormlee-first-bank/1',hostSHA256=HOST,territoryMaskSHA256=MASK,
                 region=REGION,changedPackets=len(chunks),otherPacketsUnchanged=len(old.keys()-{chunk_key(*q) for q in chunks}),
                 clientVerified=False,serverStarted=False,activated=False)
    dump=lambda v:(json.dumps(v,indent=2,sort_keys=True)+'\n').encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        path=Path(tmp)/'Stormlee-First-Bank-OFF.zip'
        with ZipFile(path,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',dump(meta))
            zip_item(z,'README.txt',b'Private Stormlee closed bank geometry only. No save or activation.\n')
        audit(path,java,jar)
        proof.update(mojangOfflineReadPassed=True,candidateSHA256=digest(path.read_bytes()))
        out.mkdir()
        (out/path.name).write_bytes(path.read_bytes())
        (out/'Stormlee-First-Bank-Proof.json').write_bytes(dump(proof))
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('source','mask','out','server-jar'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.source,a.mask,a.out,a.server_jar,a.java)))
