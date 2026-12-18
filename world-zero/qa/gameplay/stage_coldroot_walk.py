"""Stage exact Coldroot lower dry access-to-access walk; no game or EULA."""
import argparse
from pathlib import Path
from zipfile import ZipFile
from stage_redmantle_walk import stage, inspect, exact, dump, sha, WORLD
from stage_private_three_broad_fabric import reader
from compose_private_three_broad_fields import FIELDS, read, strict
from io import BytesIO

def coldroot(proof, sealed, cache, tread, base, jar, out):
    field=FIELDS[0]
    r,_=inspect(sealed,cache,tread)
    with ZipFile(BytesIO(read(proof,field.artifact,field.name))) as z:
        p=strict(z.read(field.proof))
    w,e,lower,_=p['treads']
    coords=w[:-1]+lower[:-1]+list(reversed(e))
    assert len(coords)==274 and len({tuple(q) for q in coords})==274 and [coords[0],coords[-1]]==p['oldContacts']
    block=reader(lambda filename:exact(sealed/WORLD/filename,r['regionHashes'][filename]))
    rows=[]
    for x,y,z in coords:
        m=block(x,y-1,z)
        assert m!='minecraft:air' and not m.endswith('leaves') and all(block(x,y+i,z)=='minecraft:air' for i in range(3)), (x,y,z)
        rows.append([x,y,z,m])
    for (x,y,z),(u,h,v) in zip(coords,coords[1:]):
        assert abs(x-u)+abs(z-v)==1 and abs(y-h)<=1
        assert all(block(a,max(y,h)+1,b)=='minecraft:air' for a,b in ((x,z),(u,v))),((x,y,z),(u,h,v))
    stage(base,sealed,cache,tread,jar,out)
    marker=out/'Redmantle-Vanilla-Walk.json'; doc=strict(marker.read_bytes())
    marker.unlink(); (out/'Redmantle-Lower-Dry-Tread.json').unlink()
    payload=dump(dict(schema='origins/coldroot-native-lower-dry/1',edges=273,rows=rows,geometry=r['geometrySha256']))
    (out/'Coldroot-Lower-Dry-Tread.json').write_bytes(payload)
    (out/'Coldroot-Vanilla-Walk.json').write_bytes(dump(dict(doc,tread=sha(payload),coldroot=field.new)))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('proof','sealed','cache','tread','base','jar','out'): p.add_argument('--'+k,type=Path,required=True)
    coldroot(**vars(p.parse_args()))
