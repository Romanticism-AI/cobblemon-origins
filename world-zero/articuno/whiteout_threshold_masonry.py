"""Author a mineral-lined Whiteout Roost portal on the exact existing doorway."""
from argparse import ArgumentParser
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
from whiteout_roost_l10 import ENTRY, ENTRY_OLD, RETURN, RETURN_OLD, ROOMS

HOST='7995eb602a155b7ecf3bdf5ece4511f9e153eae31f8728e1dd72bafd1c2b471f'
REGION='region/r.-2.-5.mca'
TARGET=(-42,-146)
FACES={
    (-665,156,-2325):('tuff','polished_andesite'),
    (-664,156,-2325):('tuff','calcite'),
    (-664,157,-2325):('polished_tuff','calcite'),
    (-660,156,-2325):('tuff','calcite'),
    (-660,157,-2325):('tuff','calcite'),
    (-659,156,-2325):('tuff','polished_andesite'),
    (-663,160,-2324):('tuff','calcite'),
    (-662,160,-2324):('polished_tuff','packed_ice'),
    (-661,160,-2324):('polished_tuff','calcite'),
}


def furnish(before):
    need(FACES.keys()<=before.keys(),'missing original doorway masonry')
    need(all(before[p]==m and m!=n for p,(m,n) in FACES.items()),'doorway material drift')
    return before|{p:n for p,(_,n) in FACES.items()}


def read_scene(packets):
    blocks={}
    for i,packet in packets.items():
        cx,cz=-64+i%32,-160+i//32
        if not (-45<=cx<=-37 and -149<=cz<=-140):
            continue
        blocks.update({(cx*16+x,y,cz*16+z):m.removeprefix('minecraft:') for (x,y,z),m in
                       parse_chunk(payload(packet),cx,cz).items()})
    return blocks


def compose(host):
    pin(host,HOST)
    with ZipFile(host) as z:
        prefix='ORIGINS-Private-Rehearsal/'
        old=z.read(prefix+REGION)
        regions=[p for p in z.namelist() if p.startswith(prefix+'region/') and p.endswith('.mca')]
    packets=records(old)
    before=read_scene(packets)
    intended=furnish(before)
    g=stance_graph(before)
    need(g==stance_graph(intended),'material inlay altered dry stances')
    points=(ENTRY_OLD,ENTRY,RETURN_OLD,RETURN,ROOMS['Glacier Register'])
    gate_checks={}
    for p in points:
        _,from_p=walk(before,g,p)
        _,still=walk(intended,g,p)
        need(all(q in from_p and from_p[q]==still.get(q) for q in points),'access or return distances drift')
        gate_checks[str(p)]={str(q):still[q] for q in points}
    _, approach_connected=walk(before,g,ENTRY_OLD)
    sight={}
    top={}
    for x,y,z in before:
        top[x,z]=max(y,top.get((x,z),-65))
    left,right=(-664,157,-2325),(-660,157,-2325)
    for x in range(-668,-657):
        for z in range(-2332,-2327):
            for y in sorted(g.get((x,z),())):
                stand=x,y,z
                if (stand in approach_connected and 155<=y<=157 and y==top[x,z]+1
                    and has_view(before,{},stand,left) and has_view(before,{},stand,right)):
                    sight[str(stand)]=[left,right]
    need(len(sight)>=5,'paired gate markers are not exposed from enough approach stances')
    cx,cz=TARGET
    key=chunk_key(*TARGET)
    raw=payload(packets[key])
    original=parse_chunk(raw,cx,cz)
    need(chunk_nbt(cx,cz,original)==raw,'noncanonical source metadata')
    changes={(x%16,y,z%16):'minecraft:'+v for (x,y,z),(_,v) in FACES.items()
             if (x//16,z//16)==TARGET}
    need(len(changes)==len(FACES),'candidate crosses chunk')
    revised=packets|{key:native_packet(chunk_nbt(cx,cz,original|changes))}
    native=compose_packets(old,revised)
    back=records(native)
    need(back==revised and native[4096:8192]==old[4096:8192] and read_scene(back)==intended,
         'region rewrite altered the source unexpectedly')
    counts=sum(len(parse_chunk(payload(p),-64+i%32,-160+i//32)) for i,p in back.items())
    receipt={'schema':'origins.world-zero.offline-anvil-receipt.v1','regions':
             {REGION:{'sha256':digest(native),'chunks':len(back),'dry_blocks':counts}},
             'terrain_chunks':len(back),'dry_blocks':counts}
    proof={'schema':'origins/whiteout-threshold-masonry/1','hostSHA256':HOST,
           'sourceRegionSHA256':digest(old),'region':REGION,
           'unchangedOtherRegions':len(regions)-1,'unchangedRegionPackets':len(back)-1,
           'changedMasonry':[[*p,*FACES[p]] for p in sorted(FACES)],
           'approachSightWitnesses':sight,'entryAndReturnDistances':gate_checks,
           'clientVerified':False,'serverStarted':False,'defaultActivated':False}
    return native,receipt,proof


def build(host,out,jar,java):
    need(not out.exists() and not out.is_symlink(),'choose a new candidate folder')
    native,meta,report=compose(host)
    dump=lambda obj:(json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        variant=Path(tmp)/'Whiteout-Roost-Threshold-OFF.zip'
        with ZipFile(variant,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',dump(meta))
            zip_item(z,'README.txt',b'Whiteout Roost physical entrance, offline candidate only. Not a save.\n')
        audit(variant,java,jar)
        report['mojangOfflineReadPassed']=True
        report['candidateSHA256']=digest(variant.read_bytes())
        out.mkdir()
        (out/variant.name).write_bytes(variant.read_bytes())
        (out/'Whiteout-Roost-Threshold-Proof.json').write_bytes(dump(report))
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','out','server-jar'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(build(a.host,a.out,a.server_jar,a.java)))
