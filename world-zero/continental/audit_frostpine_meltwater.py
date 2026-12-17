"""Check the exact Frostpine starter for a real closed basin. Never writes terrain."""
from argparse import ArgumentParser
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from zlib import decompress

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'platform'))
from offline_anvil import parse_chunk
from freight_and_outwash import vox_walk
from frostpine_hollow import BEDS, COMMON, LOOPS, PROFILE, TIMBER, trace, world
import sparse_world

SOURCE_SHA='823274f6aa44502162a47d7daa4042bad57d4af3309884aa998cbb36fd9c1155'
PROOF_SHA='aac2c18bd2fbbe0c2ae55d17512739e1d9ac3ccf732f6f555fa1c56673f4e4f2'
REHEARSAL_SHA='edf83174c81ecc372ed3e0a6c9a34b5420af8883395c769edaf7422c8fac02cf'
HOSTED_REHEARSAL_SHA='865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6'
REVIEWED_REHEARSAL_SHAS=frozenset((REHEARSAL_SHA,HOSTED_REHEARSAL_SHA))
AIR='minecraft:air'
NEIGHBORS=((1,0),(-1,0),(0,1),(0,-1))
# One irregular, one-block-deep miniature basin if separately approved.
# Every cell is currently solid tuff. No command or installer is emitted.
BOWL=frozenset((x,104,z) for x,z in (
    (-1288,-442),(-1287,-442),(-1288,-441),(-1287,-441),(-1286,-441)))
STANCES=((-1289,105,-441),(-1287,105,-440))


def decode_archive(z):
    chunks={}
    regions={}
    def read(p):
        x,y,z=p
        cx,cz=x//16,z//16
        if (cx,cz) not in chunks:
            region=cx//32,cz//32
            if region not in regions:
                regions[region]=zipped_region(region)
            data=regions[region]
            i=4*((cx%32)+32*(cz%32))
            off=int.from_bytes(data[i:i+3],'big')*4096
            size=int.from_bytes(data[off:off+4],'big')
            if off<8192 or size<2 or data[off+4]!=2 or size>data[i+3]*4096-4:
                raise ValueError('Missing or invalid canonical Anvil chunk')
            chunks[cx,cz]=parse_chunk(decompress(data[off+5:off+4+size]),cx,cz)
        return chunks[cx,cz].get((x%16,y,z%16),AIR)
    def zipped_region(region):
        return z.read(f'ORIGINS-Private-Rehearsal/region/r.{region[0]}.{region[1]}.mca')
    return read


def depressions(columns):
    """Find all 4-neighbour basins below each candidate water level, including stepped beds."""
    out=[]
    for floor in sorted(set(columns.values())):
        todo_cells={p for p,y in columns.items() if y<=floor}
        while todo_cells:
            origin=todo_cells.pop()
            search=deque([origin])
            body={origin}
            low_outlet=False
            while search:
                x,z=search.popleft()
                for dx,dz in NEIGHBORS:
                    q=x+dx,z+dz
                    if q not in columns:
                        low_outlet=True
                    if q in todo_cells:
                        search.append(q)
                        body.add(q)
                        todo_cells.remove(q)
            if not low_outlet:
                out.append((floor,body))
    return out


def audit(hunts,rehearsal):
    source=(hunts/'Frostpine-Hollow-Sparse-Job.json').read_bytes()
    evidence=(hunts/'Frostpine-Hollow-Proof.json').read_bytes()
    rehearsal_sha=sha256(rehearsal.read_bytes()).hexdigest()
    if ((sha256(source).hexdigest(),sha256(evidence).hexdigest())!=(SOURCE_SHA,PROOF_SHA)
            or rehearsal_sha not in REVIEWED_REHEARSAL_SHAS):
        raise ValueError('Need exact reviewed Frostpine source, proof, and five-role rehearsal')
    proof=json.loads(evidence)
    job=json.loads(source)
    cells={(c['cx']*16+x,y,c['cz']*16+z):m.removeprefix('minecraft:')
           for c in job['chunks'] for x,z,low,high,m in c['columns'] for y in range(low,high+1)}
    tops={}
    for x,y,z in cells:
        tops[x,z]=max(y,tops.get((x,z),-128))
    if {'water','sugar_cane'}&sparse_world.DRY:
        raise ValueError('Dry exporter definition changed; reconsider the blocker')
    rim={(x+a,y,z+b) for x,y,z in BOWL for a,b in NEIGHBORS}-BOWL
    floor={(x,y-1,z) for x,y,z in BOWL}
    protected=set(map(world,[*BEDS,COMMON,*[p for pair in TIMBER for p in pair]]))
    trails={world((x,PROFILE[z][3]+1,z)) for loop in LOOPS for x,z in trace(loop)}
    # Keep every published circulation step and habitat/timber review point
    # outside the proposed water footprint, even at a different height.
    if {(x,z) for x,_,z in BOWL} & {(x,z) for x,_,z in trails|protected}:
        raise ValueError('Optional meltpool would overlap the reviewed route/ecology')
    if any(cells.get(p)!='tuff' for p in BOWL|rim) or any(cells.get(p)!='stone' for p in floor):
        raise ValueError('Missing same-height non-waterloggable wall or complete stone floor')
    if any((x,y+1,z) in cells for x,y,z in BOWL|rim):
        raise ValueError('Proposed water surface is not exposed')
    with ZipFile(rehearsal) as archive:
        read=decode_archive(archive)
        for (x,z),old in tops.items():
            if read((x,old,z))!='minecraft:'+cells[x,old,z] or read((x,old+1,z))!=AIR:
                raise ValueError(f'Anvil top differs from authored Hollow at {x}, {z}')
        for p in BOWL|rim|floor|set(STANCES):
            x,y,z=p
            for q in (p,(x,y-1,z),(x,y+1,z)):
                if read(q)!=('minecraft:'+cells[q] if q in cells else AIR):
                    raise ValueError(f'Exact exported cell differs at {q}')
    # Water occupies the cells for traversal analysis but is not walkable.
    modeled=dict(cells)
    for p in BOWL:modeled[p]='water'
    mouth=tuple(proof['mouth']); rear=tuple(proof['rear'])
    old=vox_walk(cells,mouth); new=vox_walk(modeled,mouth)
    back=vox_walk(modeled,rear)
    # A timber root block itself is protected but is not a walking stance.
    traversable=trails|set(STANCES)|{k for k in protected if k in old}
    if any(k not in new or k not in back for k in traversable) or old[rear]!=new[rear] or mouth not in back:
        raise ValueError('Proposed contained shape interferes with published dry circulation')
    existing=depressions(tops)
    if existing:
        raise ValueError('Reviewed Hollow unexpectedly contains another closed flat basin; resurvey')
    return dict(site='Frostpine Hollow · Lower Meltwater Pocket (proposed)',
        status='dry substrate verified; not fishable; no terrain installer emitted',
        reviewed=dict(source_sha256=SOURCE_SHA,proof_sha256=PROOF_SHA,rehearsal_sha256=rehearsal_sha),
        exact_exported_hollow_columns=len(tops),existing_contained_basins=len(existing),
        existing_fluid_blocks=0,existing_reed_hosts=0,
        proposal=dict(tuff_cells_to_replace_in_a_separate_approved_hydrology_pass=sorted(BOWL),
                      stone_floor_keep=sorted(floor),same_height_tuff_rim_keep=sorted(rim),
                      no_contact_with_reviewed_trails_or_habitat=True, bank_stances=list(STANCES),
                      mouth_to_banks_dry_steps=[new[p] for p in STANCES],dry_rear_steps_unchanged=new[rear],
                      dry_reverse_rear_steps=back[mouth],water_above_current_floor_would_spill=True),
        native_fishing_compiled=False,cook_path_armed=False,world_modified=False)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--hunts',type=Path,required=True)
    p.add_argument('--rehearsal',type=Path,required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.hunts,a.rehearsal),indent=2,ensure_ascii=False))
