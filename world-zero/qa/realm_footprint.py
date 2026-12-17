"""Measure actual authored columns in each reserved realm from exact native Anvil."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.path[:0]=[str(Path(__file__).resolve().parent/'gameplay'),str(Path(__file__).resolve().parents[1])]
from sparse_world import bounded_read
from archive_hike_plan import AIR,FLOORS,REGION,region_chunks
from reviewed_rehearsal import PIN_FILE,classify

MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
REALMS=('articuno','zapdos','moltres')
OUTSIDE='neutral_or_unreserved'


def owners(raw):
    if sha256(raw).hexdigest()!=MASK:raise ValueError('Require independently pinned realm reserve')
    m=json.loads(raw)
    if m.get('schema')!='origins.world-zero.sparse-mask.v1' or m.get('chunk_size')!=16 or set(m['realms'])!=set(REALMS):
        raise ValueError('Unexpected exact reserve metadata')
    rows={}
    reserve={}
    for r in REALMS:
        seen=set()
        count=0
        for c in m['realms'][r]['chunks']:
            key=(c['cx'],c['cz'])
            masks=tuple(int(value,16) for value in c['rows'])
            if key in seen or len(masks)!=16 or any(not 0<=v<65536 for v in masks):
                raise ValueError('Invalid reserve rows')
            seen.add(key)
            count+=sum(v.bit_count() for v in masks)
            previous=rows.setdefault(key,{})
            if any(a&b for rr in previous.values() for a,b in zip(masks,rr)):
                raise ValueError('Overlapping realm reserve')
            previous[r]=masks
        reserve[r]=count
    return rows,reserve


def chunk_measures(data,mask):
    """Count each x/z once; an exposed surface is not connectivity."""
    used={}
    tops={}
    for (x,y,z),block in data.items():
        if block in (AIR,'minecraft:cave_air','minecraft:void_air'):continue
        used.setdefault((x,z),OUTSIDE)
        tops[x,z]=max(y,tops.get((x,z),y))
    for x,z in used:
        for realm,rows in mask.items():
            if rows[z]&(1<<x):
                used[x,z]=realm
                break
    out={}
    for (x,z),realm in used.items():
        t=tops[x,z]
        block=data[x,t,z]
        counts=out.setdefault(realm,Counter())
        counts['columns']+=1
        if block in FLOORS: # no full-floor claim for vegetation, fluids or partial models
            counts['surface_solid_columns']+=1
        else:
            counts['other_surface_columns']+=1
    return used,out


def audit(archive,maskfile):
    view=classify(archive)
    edition=view['reviewed']
    if edition is None:raise ValueError('Not an exact reviewed native rehearsal')
    rows,reserve=owners(bounded_read(maskfile))
    totals={r:Counter() for r in (*REALMS,OUTSIDE)}
    bounds={}
    chunks=set()
    with ZipFile(archive) as source:
        for p in source.namelist():
            matched=REGION.fullmatch(p)
            if not matched:continue
            for cx,cz,data in region_chunks(source.read(p),*map(int,matched.groups())):
                if (cx,cz) in chunks:raise ValueError('Repeated native chunk')
                chunks.add((cx,cz))
                local,counts=chunk_measures(data,rows.get((cx,cz),{}))
                for realm,count in counts.items():totals[realm].update(count)
                for (x,z),realm in local.items():
                    wx,wz=cx*16+x,cz*16+z
                    if realm not in bounds:bounds[realm]=[wx,wz,wx,wz]
                    a,b,c,d=bounds[realm]
                    bounds[realm]=[min(a,wx),min(b,wz),max(c,wx),max(d,wz)]
    if view!=classify(archive) or not chunks or not all(totals[r]['columns'] for r in REALMS):
        raise ValueError('Missing all-realm native source or changed archive')
    realm_fields={}
    for realm in REALMS:
        c=totals[realm];a,b,d,e=bounds[realm]
        if c['columns']>reserve[realm]:raise ValueError('Footprint exceeds reserve')
        realm_fields[realm]={'reserved_cells':reserve[realm],'authored_columns':c['columns'],
            'exposed_full_cube_columns':c['surface_solid_columns'],
            'unbuilt_reserved_cells':reserve[realm]-c['columns'],
            'fraction_of_realm_reserve_authored':round(c['columns']/reserve[realm],6),
            'authored_bbox_xz':[a,b,d,e],'fill_of_authored_bbox':round(c['columns']/((1+d-a)*(1+e-b)),6)}
    size={r:realm_fields[r]['authored_columns'] for r in REALMS}
    plan={r:realm_fields[r]['reserved_cells'] for r in REALMS}
    return {'schema':'origins/realm-native-footprint/1','archive_sha256':view['archive_sha256'],
            'geometry_sha256':json.loads(PIN_FILE.read_text())[edition]['geometry_sha256'],
            'reserve_mask_sha256':MASK,'native_chunks':len(chunks),'realm_fields':realm_fields,
            'neutral_or_unreserved_columns':totals[OUTSIDE]['columns'],
            'authored_largest_to_smallest':round(max(size.values())/min(size.values()),5),
            'reserved_largest_to_smallest':round(max(plan.values())/min(plan.values()),5),
            'footprint_only_not_playable_area':True,
            'not_certified':['reachability','environmental quality','travel time','combat','client rendering']}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('reviewed_archive',type=Path)
    p.add_argument('exact_mask',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.reviewed_archive,a.exact_mask),indent=2))
