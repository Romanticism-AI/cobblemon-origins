"""Extract exact current native Rimewood coldwater footprint for isolated climate fixture."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZipFile
import json,sys
W=Path(__file__).resolve().parents[1];sys.path[:0]=[str(W/p)for p in ('','continental','qa','platform')]
from late_cold_shore_habitats import wide
from macro_native_landmass_build import h,need
from verify_thunderhead_dreepy_hover_envelope import BASE
ORIGIN=(-1676,93,-1532);BOUNDS=(12,5,9)
def extract(archive):
    need(h(archive.read_bytes())==BASE,'wrong exact Rimewood geometry')
    with ZipFile(archive)as z:
        r=json.loads(z.read('geometry-receipt.json'))['composition']['rimewoodColdwaterPool'];raw=wide(z,-1671,-1528,10)
    x,y,z=ORIGIN;dx,dy,dz=BOUNDS
    coords={(a,b,c)for a in range(x,x+dx)for b in range(y,y+dy)for c in range(z,z+dz)}
    w={p for p in coords if raw.get(p,{}).get('Name')=='minecraft:water'}
    need(w=={tuple(p)for p in r['waterSources']} and len(w)==108 and len({p[::2]for p in w})==54,'actual cold pool water corpus differs')
    need(all(raw[p]=={'Name':'minecraft:water','Properties':{'level':'0'}}for p in w),'non-source water')
    cells=[]
    for p in sorted(coords):
        v=raw.get(p,{'Name':'minecraft:air'});need(v.get('Properties',{}) in ({},{'level':'0'}),'unreviewed fixture raw properties')
        cells.append({'offset':[p[0]-x,p[1]-y,p[2]-z],'state':v})
    return {'schema':'origins/rimewood-isolated-native-climate-corpus/1','archive':BASE,'origin':ORIGIN,'bounds':BOUNDS,'actualRawCellsIncludingAir':len(cells),'actualSourceWaterCells':108,'actualSourceColumns':54,'actualFixtureCells':cells,'positiveFreezeTargetOffset':[1,2,2],'fixtureOnly':True,'runtimeActivation':False}
if __name__=='__main__':
    p=ArgumentParser();p.add_argument('archive',type=Path);print(json.dumps(extract(p.parse_args().archive),sort_keys=True,indent=2))
