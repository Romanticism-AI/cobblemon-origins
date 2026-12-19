"""Bind a sheltered Moltres encounter footprint to the exact optional west bank."""
from argparse import ArgumentParser
import json
from math import pi
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from dove_gully_native_join import (ALTERNATE_HOST, PATCH_OWNER, REGION, ADJACENT, ROOT_NAME,
                                   plan, need, walk, reconstruct, stance_graph, records,
                                   window_block_model, digest, zip_item, audit)
from dove_gully_west_bank import tops, trace

CENTRE=(-1617,82,883)
EXIT_S=(-1594,95,884)
EXIT_N=(-1586,95,872)


def habitat(scene, original):
    g=stance_graph(scene)
    x,y,z=CENTRE
    pad={(x+dx,y,z+dz) for dx in range(-2,3) for dz in range(-2,3)}
    need(all(y in g.get((a,b),()) and (a,y+2,b) not in scene and
             (a,y-1,b) not in original for a,_,b in pad),
         'site does not have 25 new, genuinely sheltered level stances')
    relief=tops(scene)
    for a in range(x-12,x+13):
        for b in range(z-12,z+13):
            need((a,b) in relief,'bank is not a contiguous landform around the candidate')
    shell=[]
    for j in range(12):
        hit,dist,empty=trace(scene,relief,(x+.5,y+1.62,z+.5),j*pi/6,0,24)
        need(hit is not None and not empty,'habitat eye intersects the unbuilt boundary')
        shell.append([hit,dist,scene[hit]])
    p,d=walk(scene,g,CENTRE)
    need(EXIT_S in d and EXIT_N in d,'no dry escape to Ashford Road')
    lanes={}
    for k,l in ((EXIT_S,EXIT_N),(EXIT_N,EXIT_S)):
        direct=reconstruct(p,k)
        alternate,d2=walk(scene,g,CENTRE,set(direct[1:]))
        if l not in d2:
            continue
        other=reconstruct(alternate,l)
        for a,b in ((direct,other),(other,direct)):
            _,back=walk(scene,g,a[-1],set(b[1:]))
            need(back.get(CENTRE)==len(a)-1,'the dry escapes must remain reversible')
        lanes={str(k):direct,str(l):other}
        break
    need(bool(lanes),'escape lanes share a single choke')
    return {'feet':CENTRE,'flatStances':sorted(pad),'containedVistas':shell,
            'nativeRoadEscapes':lanes,
            'coverScope':'All 12 sampled horizontal eye rays hit contiguous authored rock within 24 blocks; not combat LOS.',
            'spawnAuthority':False,'rewardAuthority':False}


def export(host,bank,route,out,jar,java):
    need(not out.exists() and not out.is_symlink(),'choose new offline variant path')
    native,receipt,report=plan(host,bank,route,expected_host=ALTERNATE_HOST)
    with ZipFile(host) as z:
        model={PATCH_OWNER:records(z.read(ROOT_NAME+REGION)),
               (-3,1):records(z.read(ROOT_NAME+ADJACENT))}
    original=window_block_model(model)
    new=window_block_model(model|{PATCH_OWNER:records(native)})
    report['ashCreaseFootprint']=habitat(new,original)
    dump=lambda v:(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
    with TemporaryDirectory(dir=out.parent) as tmp:
        archive=Path(tmp)/'Dove-Gully-Ash-Crease-OFF.zip'
        with ZipFile(archive,'x') as z:
            zip_item(z,REGION,native)
            zip_item(z,'geometry-receipt.json',dump(receipt))
            zip_item(z,'README.txt',b'Dove Gully ash crease geometry candidate. No runtime, spawn, encounter or install.\n')
        audit(archive,java,jar)
        report.update(officialMojangAnvilReadPassed=True,candidateSHA256=digest(archive.read_bytes()))
        out.mkdir()
        (out/archive.name).write_bytes(archive.read_bytes())
        (out/'Dove-Gully-Ash-Crease-Proof.json').write_bytes(dump(report))
    return report


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    for n in ('host','bank','route','out','server-jar'):
        p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--java',default='java')
    a=p.parse_args()
    print(json.dumps(export(a.host,a.bank,a.route,a.out,a.server_jar,a.java)))
