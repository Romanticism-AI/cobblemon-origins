"""Measure actual authored columns in each reserved realm from exact native Anvil."""
from argparse import ArgumentParser
from collections import Counter
from functools import partial
from hashlib import file_digest, sha256
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

sys.path[:0]=[str(Path(__file__).resolve().parent/'gameplay'),str(Path(__file__).resolve().parents[1])]
from sparse_world import bounded_read
from archive_hike_plan import AIR,FLOORS,REGION,parse_chunk,region_chunks
from reviewed_rehearsal import PIN_FILE,classify

MASK='7c98557263b003b069171d5923f07ac39300d8725d710da63dd6f4cd78b2ea2c'
TWELVE_GEOMETRY='83bac63c1ef83307fc5d6268bb92b8e5b118d04ddede1c541717db3fc8cbe856'
CURRENT_GEOMETRY='7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95'
BROAD_GEOMETRY='3a8b68781b664a692d84ca1c79215b6b025c4d0cabb797362fd740283f6d21dd'
SCORIA_REVIEW='342eaaef6f64e57a631106181188be6488c4f977fd5d7af68c38504a7e48d861'
SCORIA_MATERIAL_REVIEW='46eb862fe1d49961944d3a7fad944d9139a51bd64da01fae2e6be5a9cddc6a95'
THUNDERHEAD_REVIEW='859b97c41372be29ab73f6408710dbeff1283d0bc967a8420c07406ad1a3caf7'
LATE_FRONTS='3fbdcd3894eeaaf4f5dcee9786e428b1aa25195d92bae12dd5a3edfc8d23ee92'
LATE_FRONTS_V2='3adaea7b76780ecc19cbcc52630c5afd657b730ed9492a21dda9ed5bc8d439a2'
GEOMETRY_REGION=re.compile(r'region/r\.(-?\d+)\.(-?\d+)\.mca\Z')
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


def source_identity(archive,exact_twelve_geometry,exact_current_geometry=False,exact_broad_review=False,exact_scoria_review=False,exact_scoria_material_review=False,exact_thunderhead_review=False,exact_late_fronts=False,exact_late_fronts_v2=False):
    if sum((exact_twelve_geometry,exact_current_geometry,exact_broad_review,exact_scoria_review,exact_scoria_material_review,exact_thunderhead_review,exact_late_fronts,exact_late_fronts_v2))>1:raise ValueError("Choose one exact standalone profile")
    if exact_twelve_geometry or exact_current_geometry or exact_broad_review or exact_scoria_review or exact_scoria_material_review or exact_thunderhead_review or exact_late_fronts or exact_late_fronts_v2:
        with archive.open('rb') as handle:
            observed=file_digest(handle,'sha256').hexdigest()
        if observed!=(LATE_FRONTS_V2 if exact_late_fronts_v2 else LATE_FRONTS if exact_late_fronts else THUNDERHEAD_REVIEW if exact_thunderhead_review else SCORIA_MATERIAL_REVIEW if exact_scoria_material_review else SCORIA_REVIEW if exact_scoria_review else BROAD_GEOMETRY if exact_broad_review else CURRENT_GEOMETRY if exact_current_geometry else TWELVE_GEOMETRY):
            raise ValueError('Not the exact canonical geometry profile')
        return observed,observed
    view=classify(archive)
    edition=view['reviewed']
    if edition is None:raise ValueError('Not an exact reviewed native rehearsal')
    return view['archive_sha256'],json.loads(PIN_FILE.read_text())[edition]['geometry_sha256']


def audit(archive,maskfile,*,exact_twelve_geometry=False,exact_current_geometry=False,exact_broad_review=False,exact_scoria_review=False,exact_scoria_material_review=False,exact_thunderhead_review=False,exact_late_fronts=False,exact_late_fronts_v2=False):
    identity=source_identity(archive,exact_twelve_geometry,exact_current_geometry,exact_broad_review,exact_scoria_review,exact_scoria_material_review,exact_thunderhead_review,exact_late_fronts,exact_late_fronts_v2)
    standalone=exact_twelve_geometry or exact_current_geometry or exact_broad_review or exact_scoria_review or exact_scoria_material_review or exact_thunderhead_review or exact_late_fronts or exact_late_fronts_v2
    rows,reserve=owners(bounded_read(maskfile))
    totals={r:Counter() for r in (*REALMS,OUTSIDE)}
    bounds={}
    chunks=set()
    pattern=GEOMETRY_REGION if standalone else REGION
    decoder=partial(parse_chunk,persistent_spruce=True,extra_dry={'moss_block'},wetland_plants=exact_broad_review or exact_scoria_review or exact_scoria_material_review or exact_thunderhead_review or exact_late_fronts or exact_late_fronts_v2) if standalone else parse_chunk
    with ZipFile(archive) as source:
        for p in source.namelist():
            matched=pattern.fullmatch(p)
            if not matched:continue
            for cx,cz,data in region_chunks(source.read(p),*map(int,matched.groups()),decoder=decoder):
                if (cx,cz) in chunks:raise ValueError('Repeated native chunk')
                chunks.add((cx,cz))
                local,counts=chunk_measures(data,rows.get((cx,cz),{}))
                for realm,count in counts.items():totals[realm].update(count)
                for (x,z),realm in local.items():
                    wx,wz=cx*16+x,cz*16+z
                    if realm not in bounds:bounds[realm]=[wx,wz,wx,wz]
                    a,b,c,d=bounds[realm]
                    bounds[realm]=[min(a,wx),min(b,wz),max(c,wx),max(d,wz)]
    if identity!=source_identity(archive,exact_twelve_geometry,exact_current_geometry,exact_broad_review,exact_scoria_review,exact_scoria_material_review,exact_thunderhead_review,exact_late_fronts,exact_late_fronts_v2) or not chunks or not all(totals[r]['columns'] for r in REALMS):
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
    return {'schema':'origins/realm-native-footprint/1','archive_sha256':identity[0],
            'geometry_sha256':identity[1],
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
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--exact-twelve-geometry',action='store_true',help='pinned standalone twelve-field geometry')
    mode.add_argument('--exact-current-geometry',action='store_true',help='pinned current standard geometry, not full playable coverage')
    mode.add_argument('--exact-broad-review',action='store_true',help='pinned comparison terrain only; not historical Twelve Fields')
    mode.add_argument('--exact-scoria-review',action='store_true',help='pinned extended broad Scoria comparison; not historical Twelve Fields')
    mode.add_argument("--exact-scoria-material-review",action="store_true")
    mode.add_argument("--exact-thunderhead-review",action="store_true")
    mode.add_argument("--exact-late-fronts",action="store_true")
    mode.add_argument("--exact-late-fronts-v2",action="store_true")
    a=p.parse_args()
    print(json.dumps(audit(a.reviewed_archive,a.exact_mask,exact_twelve_geometry=a.exact_twelve_geometry,exact_current_geometry=a.exact_current_geometry,exact_broad_review=a.exact_broad_review,exact_scoria_review=a.exact_scoria_review,exact_scoria_material_review=a.exact_scoria_material_review,exact_thunderhead_review=a.exact_thunderhead_review,exact_late_fronts=a.exact_late_fronts,exact_late_fronts_v2=a.exact_late_fronts_v2),indent=2))
