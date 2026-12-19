"""Physical exit cue for the Thunderhead Array return elbow, offline candidate."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/n) for n in ('moltres','continental','platform','qa')]
from dove_gully_native_join import (need,pin,digest,records,payload,parse_chunk,chunk_nbt,
                     native_packet,compose_packets,chunk_key,stance_graph,walk,zip_item,audit)
from moltres.ember_scrape_wayfinding import has_view
from moraine_seam import cross
from thunderhead_array_l10 import ANCHORS, CONTACT, RETURN

HOST='7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f'
REGION='region/r.3.-2.mca'
TARGET=(121,-57)
# A braced survey cairn rises from the high inside shoulder of the turn.
# Its dropped eastern arm follows the descending exit, not the bowl wall.
STACKS={
    (1948,-900):(138,'tuff',('andesite','andesite','yellow_terracotta','polished_andesite')),
    (1949,-900):(138,'tuff',('andesite','yellow_terracotta','polished_andesite')),
    (1949,-901):(137,'tuff',('andesite','andesite','polished_andesite')),
}
BAND=(1948,141,-900)


def sculpture(blocks):
    delta={}
    for (x,z),(base,mat,blocks_up) in STACKS.items():
        need(blocks.get((x,base,z))==mat,'survey cairn needs the exact original rock shoulder')
        for k,stone in enumerate(blocks_up,base+1):
            p=x,k,z
            need(p not in blocks and (x//16,z//16)==TARGET,'survey cairn replaces old rock or crosses chunk')
            delta[p]=stone
    return delta


def read_scene(packets):
    out={}
    for k,p in packets.items():
        cx,cz=96+k%32,-64+k//32
        if not (118<=cx<=124 and -60<=cz<=-55):
            continue
        out.update({(cx*16+x,y,cz*16+z):m.removeprefix('minecraft:') for (x,y,z),m in
                    parse_chunk(payload(p),cx,cz).items()})
    return out


def compose(host):
    pin(host,HOST)
    with ZipFile(host) as f:
        root='ORIGINS-Private-Rehearsal/'
        old=f.read(root+REGION)
        region_count=sum(n.startswith(root+'region/') and n.endswith('.mca') for n in f.namelist())
    old_packets=records(old)
    before=read_scene(old_packets)
    delta=sculpture(before)
    after=before|delta
    original,new=stance_graph(before),stance_graph(after)
    given=[(x,y,z) for (x,z),y in cross(RETURN).items()]
    checkpoints=(ANCHORS['guardian'],ANCHORS['return_'],(1947,137,-903),ANCHORS['restore'],CONTACT)
    walked={}
    for a in checkpoints:
        _,p=walk(before,original,a)
        _,q=walk(after,new,a)
        need(all(k in p and p[k]==q.get(k) for k in checkpoints),'original guardian-to-road grade changed')
        walked[str(a)]={str(k):q[k] for k in checkpoints}
    occupied_delta={p[::2] for p in delta}
    for x,y,z in given:
        need(y in new.get((x,z),()),'cairn obstructed a signed path block')
        need((x,z) not in occupied_delta,
             'cairn blocks clearance')
    band_eyes=[p for p in given if 1937<=p[0]<=1950 and has_view(after,{},p,BAND)]
    need(len(band_eyes)>=7,'cairn does not read from enough exact egress positions')
    key=chunk_key(*TARGET)
    raw=payload(old_packets[key])
    c=parse_chunk(raw,*TARGET)
    need(chunk_nbt(*TARGET,c)==raw,'noncanonical source chunk')
    native_delta={(x%16,y,z%16):'minecraft:'+v for (x,y,z),v in delta.items()}
    revised=old_packets|{key:native_packet(chunk_nbt(*TARGET,c|native_delta))}
    out=compose_packets(old,revised)
    reread=records(out)
    need(reread==revised and out[4096:8192]==old[4096:8192] and read_scene(reread)==after,
         'unexpected native packet rewrite')
    total=sum(len(parse_chunk(payload(p),96+i%32,-64+i//32)) for i,p in reread.items())
    meta={'schema':'origins.world-zero.offline-anvil-receipt.v1',
          'regions':{REGION:{'sha256':digest(out),'chunks':len(reread),'dry_blocks':total}},
          'terrain_chunks':len(reread),'dry_blocks':total}
    report={'schema':'origins/thunderhead-return-cairn/1','hostSHA256':HOST,
          'region':REGION,'unchangedOtherRegions':region_count-1,'sameRegionPacketsUntouched':len(reread)-1,
          'changedBlocks':[[*p,delta[p]] for p in sorted(delta)],'removedBlocks':0,
          'routeStancesPreserved':len(given),'pairedRouteDistances':walked,'bandViews':band_eyes,
          'clientVerified':False,'defaultActivated':False,'serverStarted':False}
    return out,meta,report


def build(host,out,jar,java):
    need(not out.exists() and not out.is_symlink(),'choose new candidate directory')
    native,meta,proof=compose(host)
    fmt=lambda d:(json.dumps(d,indent=2,sort_keys=True)+'\n').encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        candidate=Path(tmp)/'Thunderhead-Array-Return-Cairn-OFF.zip'
        with ZipFile(candidate,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',fmt(meta))
            zip_item(z,'README.txt',b'Thunderhead Array return cairn candidate, not a save.\n')
        audit(candidate,java,jar)
        proof['mojangOfflineReadPassed']=True
        proof['candidateSHA256']=digest(candidate.read_bytes())
        out.mkdir()
        (out/candidate.name).write_bytes(candidate.read_bytes())
        (out/'Thunderhead-Array-Return-Cairn-Proof.json').write_bytes(fmt(proof))
    return proof


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('host','out','server-jar'):
        p.add_argument('--'+arg,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.host,a.out,a.server_jar,a.java)))
