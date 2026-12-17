"""Compile a private ore/forge candidate from independently audited Articuno geometry."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from articuno.shelterwood_sector import voxels
from forge_economy import ORE
from qa.check_stillwing_geometry import audit

ROOT=Path(__file__).resolve().parent

def build(geometry, anchors, out):
    geo=geometry.read_bytes()
    terrain=json.loads(geo)
    layout=json.loads(anchors.read_text())
    if layout['schema']!='articuno-forge-candidate/1' or layout['level_band']!=[4,6] or not layout['seams']:
        raise ValueError('Expected reviewed Articuno levels 4–6 forge anchors')
    sites=[tuple(layout['forge_feet']),*[tuple(s['feet']) for s in layout['seams']]]
    if any(z<432 for _,_,z in sites):raise ValueError('Do not insert late ore or forge into Stillwing or Shelterwood starter terrain')
    audit(terrain,(158,112,116),(143,96,175,130),[('forge',sites[0]),*[('seam',p) for p in sites[1:]]],
          route_bounds=(1,1,terrain['width']-2,terrain['depth']-2))
    at,_=voxels(terrain)
    bench=tuple(layout['forge_bench'])
    if at(*bench).split('[',1)[0].removeprefix('minecraft:')!='blast_furnace' or sum(abs(x-y) for x,y in zip(bench,sites[0]))>4:
        raise ValueError('Forge must stand beside a real authored blast furnace')
    ores=[]
    for s in layout['seams']:
        target=s['ore']
        material='minecraft:'+at(*target).split('[',1)[0].removeprefix('minecraft:')
        if material!=ORE['Articuno'][2]:
            raise ValueError(f'{target} is not authored Frostiron host ore')
        fx,fy,fz=s['feet']
        test=(fx,target[1],fz) if fy==target[1] else (target[0],target[1]+1,target[2])
        if at(*test).split('[',1)[0].removeprefix('minecraft:') not in {'air','cave_air','void_air'}:
            raise ValueError(f'{target} has no exposed face toward player approach or above the low outcrop')
        ores.append([*target,material])
    out.mkdir(parents=True,exist_ok=True)
    audited=out/'forge-checked-voxels.json'
    audited.write_text(json.dumps({'geography_sha256':sha256(geo).hexdigest(),'voxels':ores,'reachable_feet':sites},
                                sort_keys=True,separators=(',',':')),encoding='utf-8')
    contract=out/'forge-placement-layout.json'
    contract.write_text(json.dumps({'schema':'origins-forge-layout/1','voxel_sha256':sha256(audited.read_bytes()).hexdigest(),
        'realms':[{'realm':'Articuno','level_band':[4,6],'forge_feet':layout['forge_feet'],'seams':layout['seams']}]},
        sort_keys=True,separators=(',',':')),encoding='utf-8')
    pack=out/'ORIGINS-Hangingwater-Forge-Private.zip'
    subprocess.run([sys.executable,str(ROOT/'forge_economy.py'),str(pack),'--layout',str(contract),'--checked-voxels',str(audited)],check=True)
    return pack

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('geometry',type=Path)
    p.add_argument('anchors',type=Path)
    p.add_argument('out',type=Path)
    args=p.parse_args()
    print(build(args.geometry,args.anchors,args.out))
