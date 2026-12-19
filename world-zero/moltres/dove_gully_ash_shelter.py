"""Small stratified overhang in the exact optional Moltres ash crease, offline only."""
import argparse
from collections import deque
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from dove_gully_native_join import (REGION, PATCH_OWNER, native_packet, compose_packets, digest,
    pin, need, records, payload, parse_chunk, chunk_nbt, chunk_key, window_block_model,
    stance_graph, walk, zip_item, audit)
from dove_gully_ash_crease import CENTRE, EXIT_N, EXIT_S

BASE='8a9bda375f43f4f3f5eefd2bcd248f076ee84b0010d35ae993de4c008cd718fc'
# Far lip is higher and more narrow; close shoulder slopes down toward the dry wash.
CUT={
 -1621:(882,885,85), -1622:(881,885,85), -1623:(881,885,85),
 -1624:(881,886,86), -1625:(881,886,86), -1626:(882,886,86),
 -1627:(882,885,85), -1628:(883,885,84),
}
LIP={
 -1621:{883:86,884:86},
 -1622:{881:86,882:86,883:86,884:86,885:86},
 -1623:{880:86,881:86,882:86,883:86,884:86,885:86,886:86},
 -1624:{880:87,881:87,882:87,883:87,884:87,885:87,886:87},
 -1625:{880:87,881:87,882:87,883:87,884:87,885:87,886:87},
 -1626:{881:87,882:87,883:87,884:87,885:87,886:87},
}
BACK=(-1627,82,884)
THRESHOLD=(-1621,82,883)
ADJ=((0,0,1),(0,0,-1),(0,1,0),(0,-1,0),(1,0,0),(-1,0,0))


def connected_hang(before, placed):
    pending=set(placed)-set(before)
    anchored={p for p in pending if any((p[0]+a,p[1]+b,p[2]+c) in before for a,b,c in ADJ)}
    q=deque(anchored)
    pending-=anchored
    while q:
        x,y,z=q.popleft()
        for a,b,c in ADJ:
            p=x+a,y+b,z+c
            if p in pending:
                pending.remove(p)
                q.append(p)
    return not pending


def sculpt(before):
    carve={(x,y,z) for x,(lo,hi,high) in CUT.items() for z in range(lo,hi+1)
           for y in range(82,high+1)}
    for x,_,z in carve:
        need((x,81,z) in before,'cut extends below inherited supporting bank')
    placed={}
    for x,rows in LIP.items():
        for z,y in rows.items():
            placed[x,y,z]='basalt' if x>=-1623 else 'blackstone'
            if x in (-1623,-1624) and (z in (880,886) or (x==-1624 and z<=883)):
                placed[x,y+1,z]='terracotta' if z in (880,886) else 'calcite'
    # Bedded rock exposed by the cut, not a wall erected across the footpath.
    for x,y,z in carve:
        for a,b,c in ADJ:
            k=x+a,y+b,z+c
            if k in before and k not in carve and k not in placed and 82<=k[1]<=87:
                placed[k]='blackstone' if k[0]<=-1626 or k[1]>=86 else 'basalt'
    rest={p:v for p,v in before.items() if p not in carve}
    need(not (carve & placed.keys()),'overhang crosses carved air')
    need(connected_hang(rest,placed),'unsupported terrace lip')
    after=rest|placed
    return after, {p for p in before if p not in after}, {p:v for p,v in after.items() if before.get(p)!=v}


def compose(source):
    pin(source,BASE)
    with ZipFile(source) as z:
        original=z.read(REGION)
    old=records(original)
    before=window_block_model({PATCH_OWNER:old})
    after,cut,placed=sculpt(before)
    n=stance_graph(after)
    p=stance_graph(before)
    _,back=walk(after,n,BACK)
    need(THRESHOLD in back and CENTRE in back and 7<=back[CENTRE]<=15,'dry interior does not link to ash floor')
    _,out=walk(after,n,CENTRE)
    need(out[BACK]==back[CENTRE], 'shelter grade is not reciprocal')
    checkpoints=(CENTRE,EXIT_N,EXIT_S,(-1555,98,839),(-1567,97,849),(-1592,94,894))
    for a in checkpoints:
        _,old_dist=walk(before,p,a)
        _,still=walk(after,n,a)
        need(all(k in old_dist and old_dist[k]==still.get(k) for k in checkpoints),
             'the outside signed terrain distances changed')
    # Preserve all route packets of each exact independent escape witness.
    from dove_gully_ash_crease import reconstruct
    first,d=walk(before,p,CENTRE)
    lane=reconstruct(first,EXIT_S)
    second,h=walk(before,p,CENTRE,set(lane[1:]))
    other=reconstruct(second,EXIT_N)
    for a,b in ((lane,other),(other,lane)):
        _,r=walk(after,n,CENTRE,set(b[1:]))
        _,reverse=walk(after,n,a[-1],set(b[1:]))
        need(r.get(a[-1])==reverse.get(CENTRE)==len(a)-1,'one shelter retreat changed')
        need(all(s[1] in n.get(s[::2],()) and s[1] in p.get(s[::2],()) for s in a),'retreat clearance changed')
    room=[(u,82,v) for u,(lo,hi,cap) in CUT.items() if u<=-1624 for v in range(lo,hi+1)
          if all((u,y,v) not in after for y in (82,83,84)) and (u,81,v) in after and (u,cap+1,v) in after]
    need(len(room)>=22,'interior is only a lip, not a covered dry refuge')
    changed_chunks={(x//16,z//16) for x,y,z in cut|placed.keys()}
    revised=dict(old)
    for cx,cz in changed_chunks:
        k=chunk_key(cx,cz)
        old_raw=payload(old[k])
        prev=parse_chunk(old_raw,cx,cz)
        need(chunk_nbt(cx,cz,prev)==old_raw,'refusing noncanonical old chunk')
        rem={(x%16,y,z%16) for x,y,z in cut if (x//16,z//16)==(cx,cz)}
        add={(x%16,y,z%16):'minecraft:'+m for (x,y,z),m in placed.items() if (x//16,z//16)==(cx,cz)}
        revised[k]=native_packet(chunk_nbt(cx,cz,{p:m for p,m in prev.items() if p not in rem}|add))
    native=compose_packets(original,revised)
    r=records(native)
    need(r==revised and native[4096:8192]==original[4096:8192] and
         window_block_model({PATCH_OWNER:r})==after,'unexpected native overwrite')
    total=sum(len(parse_chunk(payload(v),-128+i%32,32+i//32)) for i,v in r.items())
    meta={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':
          {REGION:{'sha256':digest(native),'chunks':len(r),'dry_blocks':total}},
          'terrain_chunks':len(r),'dry_blocks':total}
    report={'schema':'origins/dove-gully-ash-shelter/1','baseSHA256':BASE,
            'back':BACK,'mouth':THRESHOLD,'coveredDryStances':len(room),'outAndBackStepsEach':back[CENTRE],
            'carved':len(cut),'newBlocks':len(placed.keys()-before.keys()),
            'newSurfaceMaterials':len(placed.keys()&before.keys()),'changedChunkPackets':len(changed_chunks),
            'unchangedPackets':len(r)-len(changed_chunks),'retreats':[len(lane)-1,len(other)-1],
            'unchangedApproachChecks':len(checkpoints)**2,'activated':False,'clientVerified':False}
    return native,meta,report


def build(source,out,jar,java):
    need(not out.exists(),'choose new candidate output')
    native,meta,p=compose(source)
    dump=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        path=Path(tmp)/'Dove-Gully-Ash-Shelter-OFF.zip'
        with ZipFile(path,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',dump(meta))
            zip_item(z,'README.txt',b'Optional undercut terrain study. Not a save or runtime activation.\n')
        audit(path,java,jar)
        p.update(mojangOfflineReadPassed=True,candidateSHA256=digest(path.read_bytes()))
        out.mkdir()
        (out/path.name).write_bytes(path.read_bytes())
        (out/'Dove-Gully-Ash-Shelter-Proof.json').write_bytes(dump(p))
    return p


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('source','out','server-jar'):
        a.add_argument('--'+k,type=Path,required=True)
    a.add_argument('--java',default='java')
    p=a.parse_args()
    print(build(p.source,p.out,p.server_jar,p.java))
