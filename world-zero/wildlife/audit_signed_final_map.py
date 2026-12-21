"""Read-only exact V1 composed 860dad88 wildlife compatibility; no authorization or migration."""
from argparse import ArgumentParser
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json
from audit_counterpart_habitats import AIR,chunk_payload,parse_chunk
ARCHIVE='860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06'
REGION_PINS={
 'region/r.1.1.mca':'e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd',
 'region/r.-3.-1.mca':'3eb6d0b893e9ef471bb2fe505443f0c9c82207d1cfe90e433303e8002259fa7f',
 'region/r.-2.1.mca':'aa06fe18b298504d4aabd978ddf9fe9c0747ad04aa2626afff55b34810c95d85',
 'region/r.-4.-4.mca':'70e8ee0834e7dd4ee1f49b6f2093bb2ea8853a681d53cc0abcb03bf12b122ae9',
 'region/r.2.0.mca':'082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf',
}
def audit(archive):
    if sha256(archive.read_bytes()).hexdigest()!=ARCHIVE:raise ValueError('wrong exact V1 final archive')
    base=Path(__file__).resolve().parents[1]/'qa/evidence'
    rows=[]
    with ZipFile(archive) as z:
        if len(set(z.namelist()))!=len(z.namelist()):raise ValueError('duplicate regions')
        @lru_cache(None)
        def region(rx,rz):
            name=f'region/r.{rx}.{rz}.mca';raw=z.read(name)
            if REGION_PINS.get(name)!=sha256(raw).hexdigest():raise ValueError('changed exact native region')
            return raw
        @lru_cache(maxsize=32)
        def chunk(cx,cz):
            return parse_chunk(chunk_payload(region(cx//32,cz//32),cx,cz),cx,cz,
                 extra_dry={'moss_block'},persistent_spruce=True,wetland_plants=True)
        def actual(x,y,z):return chunk(x//16,z//16).get((x%16,y,z%16),AIR)
        def verify(family,bed,treads,rays=(),covers=(),sky=False,retreat=()):
            checks={}
            def expect(p,material):
                if not material.startswith('minecraft:'):material='minecraft:'+material
                old=checks.setdefault(tuple(p),material)
                if old!=material or actual(*p)!=material:raise ValueError(f'{family}: changed cell {p}')
            for x,y,z0,m in treads:
                expect((x,y-1,z0),m)
                for h in range(3):expect((x,y+h,z0),AIR)
                if sky:
                    for height in range(y+3,320):expect((x,height,z0),AIR)
            for p in rays:expect(p,AIR)
            for x,y,z0,m in covers:expect((x,y,z0),m)
            for x,y,z0,m in retreat:
                expect((x,y-1,z0),m)
                for h in range(2):
                    v=actual(x,y+h,z0)
                    if v not in (AIR,'minecraft:fern','minecraft:short_grass'):raise ValueError('changed dry retreat')
                    expect((x,y+h,z0),v)
            x,_,z0=bed
            for cx in range((x-8)//16,(x+8)//16+1):
                for cz in range((z0-8)//16,(z0+8)//16+1):chunk(cx,cz)
            loc=f'region/r.{x//512}.{z0//512}.mca'
            rows.append(dict(family=family,region=REGION_PINS[loc],strictTreads=len(treads),rays=len(rays),covers=len(covers),
                retreatTreads=len(retreat),skyVerified=sky,uniqueCells=len(checks),
                cellWitness=sha256(json.dumps(sorted(checks.items()),separators=(',',':')).encode()).hexdigest()))
        for family,name,key,pins in (('F059','Rushwater','signedRushwaterExactHabitat','exactPins'),
                                     ('F028','Frostpine','geometry',None),('F078','Ember','geometry','pins'),
                                     ('F008','Icewash','geometry','pins')):
            d=json.loads((base/f'{name}-Signed-Population-Offline.json').read_text())[key]
            if pins:treads=d[pins]
            else:
                x,y,z0=d['bed'];treads=[[*d['stand'],'andesite']]+[[i,y,j,'andesite'] for i in range(x-1,x+2) for j in range(z0-1,z0+2)]
            verify(family,d.get('bed',[-1009,87,630]),treads+d.get('retreat',[]),d.get('sightRay',[]),
                [d['cover']] if 'cover' in d else [])
        for family,name,sky in (('F062','Reedlock-Weedle-F062-Thread-Geometry-OFF',False),
                                ('F011','F011-Cleffa-Composed-Geometry-OFF',True),
                                ('F010','F010-Chingling-Composed-Geometry-OFF',False)):
            d=json.loads((base/(name+'.json')).read_text())
            verify(family,d['bed'],d.get('treads',d.get('nativeTreads')),d['rayCells'],sky=sky,
                retreat=d.get('retreatTreads',[]))
    return dict(archive=ARCHIVE,sites=rows,excluded=['F027 sibling','F013 already direct current archive'],runtimeApproved=False,migration=False)
if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--archive',type=Path,required=True)
    print(json.dumps(audit(p.parse_args().archive),indent=2))
