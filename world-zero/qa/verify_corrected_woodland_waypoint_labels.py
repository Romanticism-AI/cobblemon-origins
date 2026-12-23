"""Independent readback of exact Woodland landmark display anchors. No runtime."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
from collections import Counter
import json
from verify_signed_population_late_commercial_map import geom
W=Path(__file__).resolve().parents[1]
PIN='60f6fb65d47625e172bd1fa30ecf02b56b9fe2e152927be467a9bc515f01eeba'
def verify(archive,source):
    doc=json.loads(source.read_text())
    if sha256(archive.read_bytes()).hexdigest()!=PIN or doc['geometry']!=PIN:raise ValueError('exact Woodland archive only')
    rows=doc['waypoints']
    if len(rows)!=21 or len({r['name'] for r in rows})!=21 or Counter(r['realm'] for r in rows)!=dict.fromkeys(('articuno','zapdos','moltres'),7):raise ValueError('invalid realm landmark roster')
    with ZipFile(archive) as geometry:
        cell,_,_=geom(geometry)
        for r in rows:
            x,y,z=r['feet'];raw=[cell((x,y+k,z)) for k in (-1,0,1)]
            if raw!=r['raw'] or raw[0]['Name']=='minecraft:air' or [v['Name'] for v in raw[1:]]!=['minecraft:air']*2:raise ValueError('physical label drift '+r['name'])
    return {'geometry':PIN,'sites':21,'nativeRawCells':63,'runtimeActivated':False}
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('--source',type=Path,default=W/'qa/evidence/Dec23-Woodland-Native-Waypoint-Labels-OFF.json');a=p.parse_args();print(json.dumps(verify(a.archive,a.source),sort_keys=True))
